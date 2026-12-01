"""Author text corrections cannot change scope, expose offers or overwrite a newer revision."""
import re

import pytest

from conftest import csrf, login, post
from test_community import create, reply_data
from trolladel import create_app
from trolladel.db import get_db, init_db


def edit_values(client, post_id, **changes):
    page = client.get(f'/community/posts/{post_id}/edit')
    assert page.status_code == 200
    version = re.search(r'name="version" value="(\d+)"', page.text).group(1)
    values = {'version':version, 'title':'Rettet fiktiv tittel æøå',
              'body':'En tydeligere fiktiv beskrivelse.', 'rules':'1'}
    values.update(changes)
    return values


def row(app, post_id):
    with app.app_context():
        return dict(get_db().execute('SELECT * FROM community_posts WHERE id=?',(post_id,)).fetchone())


def test_owner_edit_changes_only_text_and_records_metadata(client, app):
    login(client)
    post_id = create(client, kind='sale', price='50,25')
    before = row(app,post_id)
    values = edit_values(client,post_id,kind='job',place='oslo',author_id='2',
                         price='1000',hidden='1',state='CLOSED')
    assert post(client,f'/community/posts/{post_id}/edit',values).status_code == 302
    after = row(app,post_id)
    assert after['title'] == values['title'] and after['body'] == values['body']
    assert after['version'] == 2 and after['edited_at']
    for field in ('author_id','kind','place','price_ore','state','hidden','created_at','submission_token'):
        assert after[field] == before[field]
    with app.app_context():
        event = dict(get_db().execute('SELECT * FROM community_edits').fetchone())
        assert (event['post_id'],event['actor_id'],event['version']) == (post_id,1,2)
        assert 'body' not in event and 'title' not in event
    page = client.get(f'/community/posts/{post_id}')
    assert '50,25 kr' in page.text and 'Innleggets tekst er redigert' in page.text


@pytest.mark.parametrize('changes', [
    {'title':''}, {'title':'x'*121}, {'body':'   '}, {'body':'x'*2001}, {'rules':''},
    {'version':''}, {'version':'0'}, {'version':'-1'}, {'version':'1.0'},
    {'version':'١'}, {'version':'9'*11},
])
def test_bad_edit_keeps_draft_without_writes(client, app, changes):
    login(client)
    post_id = create(client)
    before = row(app,post_id)
    values = edit_values(client,post_id,**changes)
    response = post(client,f'/community/posts/{post_id}/edit',values)
    assert response.status_code == 400 and 'role="alert"' in response.text
    assert 'Utkastet er beholdt' in response.text
    assert row(app,post_id) == before
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM community_edits').fetchone()[0] == 0


def test_non_owner_moderator_forgery_csrf_and_missing_post(client, app):
    login(client)
    post_id = create(client)
    before = row(app,post_id)
    data = edit_values(client,post_id)
    assert client.post(f'/community/posts/{post_id}/edit',data=data).status_code == 400
    assert client.get('/community/posts/999/edit').status_code == 404
    app.config['COMMUNITY_MODERATORS'] = (2,)
    login(client,'bjorn')
    assert client.get(f'/community/posts/{post_id}/edit').status_code == 403
    assert post(client,f'/community/posts/{post_id}/edit',dict(data,author_id='1',role='moderator')).status_code == 403
    assert 'Rediger tittel og tekst' not in client.get(f'/community/posts/{post_id}').text
    assert row(app,post_id) == before
    visitor = app.test_client()
    assert visitor.get(f'/community/posts/{post_id}/edit').status_code == 401
    assert post(visitor,f'/community/posts/{post_id}/edit',data).status_code == 401


@pytest.mark.parametrize('blocked', ['CLOSED','WITHDRAWN','hidden'])
def test_closed_withdrawn_hidden_cannot_be_edited(client, app, blocked):
    login(client)
    post_id = create(client)
    data = edit_values(client,post_id)
    if blocked == 'hidden':
        app.config['COMMUNITY_MODERATORS'] = (1,)
        assert post(client,f'/community/posts/{post_id}/moderate',{'action':'hide'}).status_code == 302
    else:
        assert post(client,f'/community/posts/{post_id}/state',{'state':blocked}).status_code == 302
    before = row(app,post_id)
    assert client.get(f'/community/posts/{post_id}/edit').status_code == 409
    assert post(client,f'/community/posts/{post_id}/edit',data).status_code == 409
    assert 'Rediger tittel og tekst' not in client.get(f'/community/posts/{post_id}').text
    assert row(app,post_id) == before


def test_two_owner_tabs_cannot_overwrite_newer_text(client, app):
    login(client)
    post_id = create(client)
    first = edit_values(client,post_id,title='First valid revision')
    other = app.test_client()
    login(other)
    stale = edit_values(other,post_id,title='Keep second draft',body='Keep second body æøå')
    assert post(client,f'/community/posts/{post_id}/edit',first).status_code == 302
    response = post(other,f'/community/posts/{post_id}/edit',stale)
    assert response.status_code == 409
    assert 'Keep second draft' in response.text and 'Keep second body æøå' in response.text
    assert '<button>Lagre tekstendringer</button>' not in response.text
    assert 'Les siste tekst og åpne nytt skjema' in response.text
    assert row(app,post_id)['title'] == 'First valid revision'
    assert row(app,post_id)['version'] == 2


@pytest.mark.parametrize('cycle', ['status','moderation'])
def test_status_or_moderation_roundtrip_invalidates_stale_edit(client, app, cycle):
    login(client)
    post_id = create(client)
    data = edit_values(client,post_id)
    if cycle == 'status':
        post(client,f'/community/posts/{post_id}/state',{'state':'CLOSED'})
        post(client,f'/community/posts/{post_id}/state',{'state':'OPEN'})
    else:
        app.config['COMMUNITY_MODERATORS'] = (2,)
        moderator = app.test_client()
        login(moderator,'bjorn')
        post(moderator,f'/community/posts/{post_id}/moderate',{'action':'hide'})
        post(moderator,f'/community/posts/{post_id}/moderate',{'action':'show'})
    response = post(client,f'/community/posts/{post_id}/edit',data)
    assert response.status_code == 409 and 'siden du åpnet skjemaet' in response.text
    assert row(app,post_id)['version'] == 3
    assert row(app,post_id)['edited_at'] is None


def test_noop_and_retries_do_not_make_extra_edit_events(client, app):
    login(client)
    post_id = create(client)
    original = row(app,post_id)
    data = edit_values(client,post_id,title=original['title'],body=original['body'])
    assert post(client,f'/community/posts/{post_id}/edit',data).status_code == 302
    assert row(app,post_id) == original
    # A status that is already selected also leaves the version alone.
    assert post(client,f'/community/posts/{post_id}/state',{'state':'OPEN'}).status_code == 302
    assert row(app,post_id) == original
    changed = edit_values(client,post_id)
    assert post(client,f'/community/posts/{post_id}/edit',changed).status_code == 302
    assert post(client,f'/community/posts/{post_id}/edit',changed).status_code == 409
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM community_edits').fetchone()[0] == 1


def test_edits_preserve_public_replies_and_private_offer_isolation(client, app):
    login(client)
    chat = create(client)
    job = create(client,kind='job')
    login(client,'bjorn')
    post(client,f'/community/posts/{chat}/reply',reply_data(client,chat,'Existing public reply'))
    post(client,f'/community/posts/{job}/offer',{'body':'Private original offer','amount':'250,50'})
    with app.app_context():
        db = get_db()
        old_reply = tuple(db.execute('SELECT * FROM community_replies').fetchone())
        old_offer = tuple(db.execute('SELECT * FROM community_offers').fetchone())
    login(client)
    assert 'Private original offer' not in client.get(f'/community/posts/{job}/edit').text
    for post_id in (chat,job):
        assert post(client,f'/community/posts/{post_id}/edit',edit_values(client,post_id)).status_code == 302
    assert 'Private original offer' in client.get(f'/community/posts/{job}').text
    login(client,'celine')
    page = client.get(f'/community/posts/{job}')
    assert 'Private original offer' not in page.text and '250,50 kr' not in page.text
    assert 'Tidligere svar er bevart' in page.text
    with app.app_context():
        db = get_db()
        assert tuple(db.execute('SELECT * FROM community_replies').fetchone()) == old_reply
        assert tuple(db.execute('SELECT * FROM community_offers').fetchone()) == old_offer


def test_text_is_escaped_and_get_is_readonly(client, app):
    login(client)
    post_id = create(client)
    before = row(app,post_id)
    client.get(f'/community/posts/{post_id}/edit')
    assert row(app,post_id) == before
    values = edit_values(client,post_id,title='<script>bad()</script>',body='<img src=x onerror=bad()> æøå')
    assert post(client,f'/community/posts/{post_id}/edit',values).status_code == 302
    page = client.get(f'/community/posts/{post_id}')
    assert '<script>bad()</script>' not in page.text
    assert '&lt;script&gt;bad()&lt;/script&gt;' in page.text
    assert '<img src=x onerror=bad()>' not in page.text
    assert '&lt;img src=x onerror=bad()&gt; æøå' in page.text
    form = client.get(f'/community/posts/{post_id}/edit')
    assert '<script>bad()</script>' not in form.text


def test_edit_activity_limit_is_transactional(client, app):
    login(client)
    post_id = create(client)
    for number in range(15):
        values = {'version':str(number+1),'title':f'Fiktiv rettelse {number}',
                  'body':'Test only','rules':'1'}
        assert post(client,f'/community/posts/{post_id}/edit',values).status_code == 302
    before = row(app,post_id)
    values = {'version':'16','title':'Rate rejected','body':'Test only','rules':'1'}
    assert post(client,f'/community/posts/{post_id}/edit',values).status_code == 429
    assert row(app,post_id) == before
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM community_edits').fetchone()[0] == 15
        assert not get_db().execute('PRAGMA foreign_key_check').fetchall()


def test_additive_upgrade_of_legacy_community_preserves_records(client, app):
    login(client)
    post_id = create(client)
    before = row(app,post_id)
    with app.app_context():
        db = get_db()
        # Only this isolated, synthetic fixture simulates the previous schema.
        db.execute('ALTER TABLE community_posts DROP COLUMN edited_at')
        db.execute('ALTER TABLE community_posts DROP COLUMN version')
        init_db()
        init_db()
        result = dict(db.execute('SELECT * FROM community_posts WHERE id=?',(post_id,)).fetchone())
        assert result == before and result['version'] == 1 and result['edited_at'] is None
        assert not db.execute('PRAGMA foreign_key_check').fetchall()


def test_public_demo_still_disables_all_edit_access(tmp_path):
    app = create_app({'TESTING':True,'SECRET_KEY':'isolated-only','PUBLIC_DEMO':True,
                      'DATABASE':str(tmp_path/'test.sqlite'),'UPLOAD_FOLDER':str(tmp_path/'uploads')})
    client = app.test_client()
    login(client)
    assert client.get('/community/posts/1/edit').status_code == 404
    assert post(client,'/community/posts/1/edit',{'title':'wrong'}).status_code == 404
