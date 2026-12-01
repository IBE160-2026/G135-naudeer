import json
from html import unescape
import re

import pytest

from conftest import login, post, request_loan
from trolladel.db import get_db, init_db
from trolladel.discovery import location, map_groups
from trolladel.inbox import unread_count


def populate(app):
    with app.app_context():
        db = get_db()
        db.execute("UPDATE items SET category='tools',latitude_tenths=634,longitude_tenths=103 WHERE id=1")
        for title, area, category, price, lat, lon in [
            ('Sag', 'Molde', 'tools', 5000, 628, 72),
            ('Tepperenser', 'Oslo', 'cleaning', 2500, 599, 108),
            ('Hagesaks', 'Trolla', 'garden', 0, 634, 103),
        ]:
            db.execute('INSERT INTO items(owner_id,title,description,condition,area,image,daily_price_ore,category,latitude_tenths,longitude_tenths) VALUES(1,?,?,?,?,?,?,?,?,?)',
                       (title, 'Fiktiv test', 'God', area, 'demo-drill.png', price, category, lat, lon))


@pytest.mark.parametrize('query,titles', [
    ('q=DRILL', ['Batteridrill']), ('area=molde', ['Sag']),
    ('category=cleaning', ['Tepperenser']), ('mode=free', ['Batteridrill', 'Hagesaks']),
    ('mode=rental&max_price=25', ['Tepperenser']), ('max_price=0', ['Batteridrill', 'Hagesaks']),
    ('category=tools&area=molde&mode=rental&max_price=50', ['Sag']), ('q=does-not-exist', [])
])
def test_discovery_filters_and_map_have_same_items(client, app, query, titles):
    populate(app)
    response = client.get('/?' + query)
    assert response.status_code == 200
    assert f'{len(titles)} treff' in response.text
    for title in ('Batteridrill', 'Sag', 'Tepperenser', 'Hagesaks'):
        assert (f'<h3>{title}</h3>' in response.text) == (title in titles)
    payload = json.loads(unescape(re.search(r'data-groups="([^"]*)"', response.text).group(1)))
    assert sorted(item['title'] for group in payload for item in group['items']) == sorted(titles)
    assert 'contact' not in str(payload) and 'example.invalid' not in response.text


@pytest.mark.parametrize('query', ['category=unknown', 'mode=unknown', 'max_price=-1', 'max_price=NaN', 'sort=bad', 'q=' + 'x'*121])
def test_bad_filters_show_explanation(client, query):
    response = client.get('/?' + query)
    assert response.status_code == 400 and 'role="alert"' in response.text


def test_sort_and_grouping(client, app):
    populate(app)
    text = client.get('/?mode=rental&sort=price').text
    assert text.index('<h3>Tepperenser</h3>') < text.index('<h3>Sag</h3>')
    text = client.get('/?mode=rental&sort=price_desc').text
    assert text.index('<h3>Sag</h3>') < text.index('<h3>Tepperenser</h3>')
    with app.app_context():
        groups = map_groups(get_db().execute('SELECT * FROM items').fetchall())
        assert len(groups) == 3
        assert len(next(group for group in groups if group['lat'] == 63.4)['items']) == 2


@pytest.mark.parametrize('lat,lon', [('NaN','10'), ('Infinity','10'), ('63',''), ('0','10'), ('63','99')])
def test_invalid_location(lat, lon):
    with pytest.raises(ValueError):
        location(lat, lon)


def test_coarse_location_and_migration_preserve_data(client, app):
    assert location('63.4359', '10.3169') == (634,103)
    assert location('', '') == (None,None)
    login(client)
    data = {'title': 'Drill', 'description': 'Fiktiv', 'condition': 'God', 'area':'Trolla',
            'category': 'tools', 'latitude': '63.4359', 'longitude': '10.3169'}
    assert post(client, '/items/1/edit', data).status_code == 302
    with app.app_context():
        init_db()
        row = get_db().execute('SELECT * FROM items WHERE id=1').fetchone()
        assert (row['latitude_tenths'],row['longitude_tenths'],row['category']) == (634,103,'tools')
    form = client.get('/items/1/edit').text
    assert '63.4359' not in form and '10.3169' not in form
    assert 'value="63.4"' in form
    assert post(client, '/items/1/edit', dict(data, category='bad')).status_code == 400
    assert post(client, '/items/1/edit', dict(data, latitude='', longitude='')).status_code == 302
    with app.app_context():
        assert get_db().execute('SELECT latitude_tenths FROM items WHERE id=1').fetchone()[0] is None


def test_inbox_participant_messages_unread_events_and_escape(client, app):
    login(client, 'bjorn')
    loan = request_loan(client)
    assert post(client, f'/messages/{loan}', {'body':'Kan jeg hente kl. 18?', 'sender_id':'1'}).status_code == 302
    with app.app_context():
        assert unread_count(get_db(), 1) == 2  # request + message
        assert unread_count(get_db(), 2) == 0
        assert get_db().execute('SELECT sender_id FROM messages').fetchone()[0] == 2
    login(client)
    assert '2 uleste' in client.get('/messages').text
    assert 'Kan jeg hente kl. 18?' in client.get(f'/messages/{loan}').text
    with app.app_context():
        assert unread_count(get_db(),1) == 2  # GET never changes read state
    assert post(client, f'/messages/{loan}', {'action':'read'}).status_code == 302
    with app.app_context():
        assert unread_count(get_db(),1) == 0
    assert post(client, f'/messages/{loan}', {'body':'<script>alert(1)</script>'}).status_code == 302
    assert '&lt;script&gt;alert(1)&lt;/script&gt;' in client.get(f'/messages/{loan}').text
    login(client, 'bjorn')
    assert '1 uleste' in client.get('/messages').text
    assert post(client, f'/messages/{loan}', {'action':'read'}).status_code == 302
    login(client)
    assert post(client, f'/loans/{loan}/accept').status_code == 302
    with app.app_context():
        assert unread_count(get_db(),2) == 1
    login(client, 'celine')
    assert 'Kan jeg hente' not in client.get('/messages').text
    assert client.get(f'/messages/{loan}').status_code == 404
    assert post(client, f'/messages/{loan}', {'body':'Hacked'}).status_code == 404
    assert post(client, f'/messages/{loan}', {'action':'read'}).status_code == 404
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM messages').fetchone()[0] == 2
        assert unread_count(get_db(),3) == 0


def test_message_validation_csrf_and_no_status_changes(client, app):
    assert client.get('/messages').status_code == 401
    login(client, 'bjorn')
    loan = request_loan(client)
    for body in ('', '   ', 'x'*2001):
        assert post(client, f'/messages/{loan}', {'body':body}).status_code == 400
    assert client.post(f'/messages/{loan}', data={'body':'Missing CSRF'}).status_code == 400
    assert post(client, f'/messages/{loan}', {'body':'Hallo'}).status_code == 302
    with app.app_context():
        assert get_db().execute('SELECT state FROM loans').fetchone()[0] == 'REQUESTED'
        assert get_db().execute('SELECT COUNT(*) FROM messages').fetchone()[0] == 1
