"""Discovery snapshots and account-scoped favorites do not replace booking locks."""
import json
import re
from datetime import date
from html import unescape
from urllib.parse import parse_qs, urlsplit

import pytest

from conftest import login, post, request_loan
from test_journey import RenderedPage
from trolladel.db import get_db, init_db
from trolladel.loans import LoanError, transition


def add_booking(app, state='ACCEPTED', start='2026-10-11', end='2026-10-13'):
    with app.app_context():
        get_db().execute('INSERT INTO loans(item_id,borrower_id,start_date,end_date,state) VALUES(1,2,?,?,?)',
                         (start, end, state))


def titles(response):
    return re.findall(r'<h3>(Batteridrill)</h3>', response.text)


@pytest.mark.parametrize('state,expected', [('ACCEPTED',False), ('COLLECTED',False),
                                          ('REQUESTED',True), ('RETURNED',True),
                                          ('DECLINED',True), ('CANCELLED',True)])
def test_dates_only_hide_reserving_states(client, app, state, expected):
    add_booking(app, state)
    response = client.get('/?start_date=2026-10-12&end_date=2026-10-12')
    assert response.status_code == 200 and bool(titles(response)) == expected
    assert 'contact' not in response.text and 'example.invalid' not in response.text
    # Public response contains no loan state, identifiers, or participant details.
    assert 'Bjørn Eksempel' not in response.text and state not in response.text


@pytest.mark.parametrize('start,end,expected', [
    ('2026-10-10','2026-10-11',False), ('2026-10-13','2026-10-14',False),
    ('2026-10-11','2026-10-13',False), ('2026-10-10','2026-10-14',False),
    ('2026-10-10','2026-10-10',True), ('2026-10-14','2026-10-14',True)])
def test_date_boundaries_are_inclusive(client, app, start, end, expected):
    add_booking(app)
    response = client.get('/', query_string={'start_date': start, 'end_date': end})
    assert bool(titles(response)) == expected
    payload = json.loads(unescape(re.search(r'data-groups="([^"]*)"', response.text).group(1)))
    assert payload == []  # starter has no coordinates


@pytest.mark.parametrize('query', [
    'start_date=2026-10-10', 'end_date=2026-10-10',
    'start_date=2026-10-09&end_date=2026-10-12',
    'start_date=2026-10-12&end_date=2026-10-10',
    'start_date=2026-02-30&end_date=2026-10-10',
    'start_date=20261010&end_date=2026-10-12', 'favorites=bad'])
def test_invalid_filters_explain_and_retain_input(client, query):
    response = client.get('/?' + query)
    assert response.status_code == 400 and 'role="alert"' in response.text
    assert not titles(response)
    if query.startswith('start_date='):
        assert f'value="{query.split("=",1)[1].split("&",1)[0]}"' in response.text


def test_overdue_collected_blocks_future_until_owner_confirms(client, app, clock):
    add_booking(app, 'COLLECTED', '2026-10-08', '2026-10-09')
    query = '/?start_date=2026-10-20&end_date=2026-10-21'
    assert not titles(client.get(query))
    assert 'Ikke tilgjengelig nå' in client.get('/items/1?start_date=2026-10-20&end_date=2026-10-21').text
    with app.app_context():
        transition(get_db(), 1, 1, 'return', clock['today'])
    assert titles(client.get(query))


def test_period_price_dates_and_snapshot_recheck(client, app, clock):
    with app.app_context():
        get_db().execute('UPDATE items SET daily_price_ore=5025,latitude_tenths=634,longitude_tenths=103 WHERE id=1')
    path = '/?start_date=2026-10-10&end_date=2026-10-12'
    response = client.get(path)
    assert '150,75 kr totalt · 3 dager' in response.text
    assert '/items/1?start_date=2026-10-10&amp;end_date=2026-10-12' in response.text
    payload = json.loads(unescape(re.search(r'data-groups="([^"]*)"', response.text).group(1)))
    assert payload[0]['items'][0]['id'] == 1
    detail = client.get('/items/1?start_date=2026-10-10&end_date=2026-10-12')
    assert '150,75 kr totalt' in detail.text and 'Ingen kjent bookingkonflikt' in detail.text
    assert 'ingen reservasjon' not in detail.text  # actual copy uses "ikke en reservasjon"
    assert 'ikke en reservasjon' in detail.text
    # A later booking invalidates that snapshot; acceptance still checks in its lock.
    add_booking(app, start='2026-10-10', end='2026-10-12')
    login(client, 'bjorn')
    assert post(client, '/items/1/request', {'start_date':'2026-10-10', 'end_date':'2026-10-12', 'preview':'1'}).status_code == 200
    with app.app_context():
        db = get_db()
        row = db.execute("INSERT INTO loans(item_id,borrower_id,start_date,end_date) VALUES(1,3,'2026-10-10','2026-10-12')")
        with pytest.raises(LoanError):
            transition(db, row.lastrowid, 1, 'accept', clock['today'])
        assert db.execute('SELECT state FROM loans WHERE id=?', (row.lastrowid,)).fetchone()[0] == 'REQUESTED'


def test_free_same_day_price_and_detail_validation(client):
    assert '0,00 kr totalt · 1 dag' in client.get('/?start_date=2026-10-10&end_date=2026-10-10').text
    assert client.get('/items/1?start_date=invalid&end_date=2026-10-10').status_code == 400
    assert 'role="alert"' in client.get('/items/1?start_date=invalid&end_date=2026-10-10').text


def test_favorites_rendered_forms_idempotence_and_user_isolation(client, app):
    assert client.get('/?favorites=1').status_code == 401
    assert post(client, '/items/1/favorite', {'saved':'1'}).status_code == 401
    login(client, 'bjorn')
    form = next(form for form in RenderedPage(client.get('/?q=DRILL').text).forms
                if form['action'] == '/items/1/favorite')
    assert form['method'] == 'post' and form['fields']['next'] == '/?q=DRILL'
    assert client.post(form['action'], data=form['fields']).headers['Location'] == '/?q=DRILL'
    assert client.post(form['action'], data=form['fields']).status_code == 302
    assert 'aria-pressed="true"' in client.get('/?favorites=1').text
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM favorites').fetchone()[0] == 1
        assert get_db().execute('SELECT user_id FROM favorites').fetchone()[0] == 2
    login(client, 'celine')
    assert not titles(client.get('/?favorites=1'))
    assert post(client, '/items/1/favorite', {'saved':'0','user_id':'2'}).status_code == 302
    login(client, 'bjorn')
    assert titles(client.get('/?favorites=1'))
    assert post(client, '/items/1/favorite', {'saved':'0'}).status_code == 302
    assert post(client, '/items/1/favorite', {'saved':'0'}).status_code == 302
    assert not titles(client.get('/?favorites=1'))


@pytest.mark.parametrize('destination', ['https://evil.invalid', '//evil.invalid', '/messages',
    '/items/2', '/\\evil.invalid', '/?q=x\nLocation:test', 'http://[', '/#elsewhere'])
def test_favorite_redirect_cannot_leave_allowed_page(client, app, destination):
    login(client)
    assert post(client, '/items/1/favorite', {'saved':'1', 'next':destination}).status_code == 400
    with app.app_context():
        assert not get_db().execute('SELECT * FROM favorites').fetchall()


def test_favorite_csrf_missing_item_get_and_reinitialization(client, app):
    login(client)
    assert client.post('/items/1/favorite', data={'saved':'1'}).status_code == 400
    assert client.get('/items/1/favorite').status_code == 405
    assert post(client, '/items/999/favorite', {'saved':'1'}).status_code == 404
    assert post(client, '/items/1/favorite', {'saved':'toggle'}).status_code == 400
    assert post(client, '/items/1/favorite', {'saved':'1'}).status_code == 302
    with app.app_context():
        db = get_db()
        before = {table:[tuple(row) for row in db.execute(f'SELECT * FROM {table}')] for table in ('users','items','loans','favorites')}
        init_db()
        init_db()
        after = {table:[tuple(row) for row in db.execute(f'SELECT * FROM {table}')] for table in before}
        assert before == after and not db.execute('PRAGMA foreign_key_check').fetchall()


def test_chips_categories_empty_state_and_escape(client, app):
    with app.app_context():
        get_db().execute("UPDATE items SET category='tools' WHERE id=1")
    login(client)
    post(client, '/items/1/favorite', {'saved':'1'})
    response = client.get('/?q=drill&area=Trolla&category=tools&favorites=1&start_date=2026-10-10&end_date=2026-10-12')
    assert '1 treff' in response.text
    link = unescape(re.search(r'href="([^"]*)" aria-label="Fjern Område:', response.text).group(1))
    params = parse_qs(urlsplit(link).query)
    assert 'area' not in params and params['favorites'] == ['1'] and params['end_date'] == ['2026-10-12']
    assert 'Ingen treff akkurat nå' in client.get('/?q=nonexistent').text
    assert '&lt;script&gt;' in client.get('/?q=%3Cscript%3E').text
    # No-JS behavior: forms and buttons submit normal HTML, not nested in links/forms.
    forms = RenderedPage(response.text).forms
    assert any(form['method'] == 'get' and form['fields'].get('favorites') == '1' for form in forms)
    assert any(form['method'] == 'post' and form['action'].endswith('/favorite') for form in forms)
