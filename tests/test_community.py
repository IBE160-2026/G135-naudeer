"""A community prototype must not weaken the existing loan or privacy boundaries."""
import re

import pytest

from conftest import csrf, login, post
from trolladel import create_app
from trolladel.community import KINDS
from trolladel.community_demo import seed_community_demo
from trolladel.db import get_db, init_db


def draft(client, **changes):
    client.get('/community/new')
    with client.session_transaction() as session:
        token = session['community_post_token']
    values = {'place':'trolla','kind':'discussion','title':'Fiktiv naboprat',
              'body':'En hyggelig samtale i en testdemo.', 'rules':'1', 'submission_token':token}
    values.update(changes)
    return values


def create(client, **changes):
    response = post(client, '/community/new', draft(client,**changes))
    assert response.status_code == 302
    return int(response.headers['Location'].rsplit('/',1)[1])


def reply_data(client, post_id, body='Fiktivt svar'):
    client.get(f'/community/posts/{post_id}')
    with client.session_transaction() as session:
        token = session['community_reply_tokens'][str(post_id)]
    return {'body':body,'submission_token':token}


@pytest.mark.parametrize('kind', list(KINDS))
def test_kinds_create_valid_separated_posts(client, app, kind):
    login(client)
    post_id = create(client,kind=kind,price='450,50',author_id='2',hidden='1')
    with app.app_context():
        row = get_db().execute('SELECT * FROM community_posts WHERE id=?',(post_id,)).fetchone()
        assert (row['author_id'],row['hidden'],row['state']) == (1,0,'OPEN')
        assert row['price_ore'] == (45050 if kind=='sale' else None)
        assert get_db().execute('SELECT COUNT(*) FROM loans').fetchone()[0] == 0
    page = client.get(f'/community/posts/{post_id}')
    assert page.status_code == 200
    assert ('Ditt offentlige svar' in page.text) == (kind!='job')
    assert ('Private svar på oppdraget' in page.text) == (kind=='job')
    if kind=='sale':
        assert '450,50 kr' in page.text and 'ikke leie per dag' in page.text


@pytest.mark.parametrize('changes', [
    {'title':''}, {'title':'x'*121}, {'body':'   '}, {'body':'x'*2001},
    {'kind':'unknown'}, {'place':'unknown'}, {'rules':''},
    {'kind':'sale','price':'0'}, {'kind':'sale','price':'NaN'},
    {'kind':'sale','price':'-1'}, {'kind':'sale','price':'10.999'}, {'submission_token':'forged'}])
def test_invalid_create_retains_text_without_partial_write(client, app, changes):
    login(client)
    values = draft(client,**changes)
    response = post(client,'/community/new',values)
    assert response.status_code == 400 and 'role="alert"' in response.text
    with app.app_context():
        assert not get_db().execute('SELECT * FROM community_posts').fetchall()
        assert not get_db().execute('SELECT * FROM community_activity').fetchall()


def test_create_csrf_replay_and_reinitialization(client, app):
    assert client.get('/community/new').status_code == 401
    login(client)
    values = draft(client)
    assert client.post('/community/new',data=values).status_code == 400
    first = post(client,'/community/new',values)
    second = post(client,'/community/new',values)
    assert first.status_code == second.status_code == 302
    assert first.headers['Location'] == second.headers['Location']
    with app.app_context():
        db = get_db()
        before = {table:[tuple(row) for row in db.execute(f'SELECT * FROM {table}')] for table in ('users','items','community_posts','community_activity')}
        init_db()
        init_db()
        assert before == {table:[tuple(row) for row in db.execute(f'SELECT * FROM {table}')] for table in before}
        assert not db.execute('PRAGMA foreign_key_check').fetchall()


def test_public_replies_escape_csrf_retry_and_read_only_get(client, app):
    login(client)
    post_id = create(client,title='<script>Fiktiv æøå</script>')
    login(client,'bjorn')
    values = reply_data(client,post_id, '<img src=x onerror=alert(1)>')
    path = f'/community/posts/{post_id}/reply'
    assert client.post(path,data=values).status_code == 400
    assert post(client,path,dict(values,author_id='1')).status_code == 302
    assert post(client,path,values).status_code == 302
    with app.app_context():
        db = get_db()
        row = db.execute('SELECT * FROM community_replies').fetchone()
        assert row['author_id'] == 2
        assert db.execute('SELECT COUNT(*) FROM community_replies').fetchone()[0] == 1
        before = [tuple(row) for row in db.execute('SELECT * FROM community_activity')]
    response = client.get(f'/community/posts/{post_id}')
    assert '&lt;script&gt;' in response.text and '&lt;img src=x onerror=alert(1)&gt;' in response.text
    with app.app_context():
        assert before == [tuple(row) for row in get_db().execute('SELECT * FROM community_activity')]


def test_reply_token_cannot_be_used_on_other_post(client, app):
    login(client)
    one, two = create(client), create(client,title='En annen test')
    values = reply_data(client,one)
    reply_data(client,two)
    assert post(client,f'/community/posts/{two}/reply',values).status_code == 400
    with app.app_context():
        assert not get_db().execute('SELECT * FROM community_replies').fetchall()


def test_private_offer_access_and_upsert_never_public(client, app):
    login(client)
    post_id = create(client,kind='job')
    login(client,'bjorn')
    path = f'/community/posts/{post_id}/offer'
    assert client.post(path,data={'body':'Private-Secret-Alpha','amount':'125,50'}).status_code == 400
    values = {'body':'Private-Secret-Alpha','amount':'125,50','sender_id':'3'}
    assert post(client,path,values).status_code == 302
    assert post(client,path,values).status_code == 302
    assert 'Private-Secret-Alpha' in client.get(f'/community/posts/{post_id}').text
    login(client,'celine')
    assert 'Private-Secret-Alpha' not in client.get(f'/community/posts/{post_id}').text
    assert '125,50 kr' not in client.get(f'/community/posts/{post_id}').text
    assert post(client,path,{'body':'Private-Secret-Beta','amount':'0'}).status_code == 302
    response = client.get(f'/community/posts/{post_id}')
    assert 'Private-Secret-Beta' in response.text and 'Private-Secret-Alpha' not in response.text
    login(client)
    response = client.get(f'/community/posts/{post_id}')
    assert 'Private-Secret-Alpha' in response.text and 'Private-Secret-Beta' in response.text
    assert post(client,path,{'body':'Own offer'}).status_code == 400
    assert post(client,f'/community/posts/{post_id}/reply',reply_data(client,post_id)).status_code == 400
    assert 'Private-Secret-Alpha' not in client.get('/community').text
    post(client,'/logout')
    response = client.get(f'/community/posts/{post_id}')
    assert 'Private-Secret-Alpha' not in response.text and 'Private-Secret-Beta' not in response.text
    assert '125,50 kr' not in response.text and 'Bjørn Eksempel' not in response.text
    with app.app_context():
        rows = get_db().execute('SELECT sender_id,amount_ore FROM community_offers ORDER BY sender_id').fetchall()
        assert [tuple(row) for row in rows] == [(2,12550),(3,0)]


@pytest.mark.parametrize('amount', ['-1','NaN','Infinity','10.111','100000','word'])
def test_offer_invalid_price_never_overwrites_existing(client, app, amount):
    login(client)
    post_id = create(client,kind='job')
    login(client,'bjorn')
    path = f'/community/posts/{post_id}/offer'
    assert post(client,path,{'body':'Original','amount':''}).status_code == 302
    assert post(client,path,{'body':'New','amount':amount}).status_code == 400
    with app.app_context():
        row = get_db().execute('SELECT body,amount_ore FROM community_offers').fetchone()
        assert tuple(row) == ('Original',None)


def test_owner_state_permissions_closure_and_hidden_remains_hidden(client, app):
    login(client)
    post_id = create(client)
    path = f'/community/posts/{post_id}'
    other = app.test_client()
    login(other,'bjorn')
    assert post(other,path+'/state',{'state':'CLOSED','author_id':'1'}).status_code == 403
    values = reply_data(other,post_id)
    assert post(client,path+'/state',{'state':'CLOSED'}).status_code == 302
    assert post(other,path+'/reply',values).status_code == 409
    assert post(client,path+'/state',{'state':'WITHDRAWN'}).status_code == 302
    assert client.get(path).status_code == 200
    assert other.get(path).status_code == 404
    assert 'Fiktiv naboprat' not in other.get('/community').text
    with app.app_context():
        get_db().execute('UPDATE community_posts SET hidden=1 WHERE id=?',(post_id,))
    assert post(client,path+'/state',{'state':'OPEN'}).status_code == 302
    assert other.get(path).status_code == 404


def test_reports_are_private_and_moderator_is_server_configured(client, app):
    login(client,'bjorn')
    post_id = create(client)
    path = f'/community/posts/{post_id}'
    login(client,'celine')
    assert post(client,path+'/report',{'reason':'privacy','note':'Internal-report-note'}).status_code == 302
    assert post(client,path+'/report',{'reason':'privacy','note':'Internal-report-note'}).status_code == 302
    assert client.get('/community/moderation').status_code == 403
    assert post(client,path+'/moderate',{'action':'hide','role':'moderator'}).status_code == 403
    assert 'Internal-report-note' not in client.get(path).text
    login(client,'bjorn')
    assert 'Internal-report-note' not in client.get(path).text
    app.config['COMMUNITY_MODERATORS'] = (1,)
    login(client)
    assert 'Internal-report-note' in client.get('/community/moderation').text
    assert post(client,path+'/moderate',{'action':'hide'}).status_code == 302
    login(client,'celine')
    assert client.get(path).status_code == 404
    login(client)
    assert post(client,path+'/moderate',{'action':'show'}).status_code == 302
    login(client,'celine')
    assert client.get(path).status_code == 200
    with app.app_context():
        db = get_db()
        assert db.execute('SELECT COUNT(*) FROM community_reports').fetchone()[0] == 1
        assert db.execute('SELECT state FROM community_reports').fetchone()[0] == 'REVIEWED'
        assert db.execute('SELECT COUNT(*) FROM community_moderation').fetchone()[0] == 2


@pytest.mark.parametrize('path', ['/community/new','/community/posts/1/reply','/community/posts/1/offer',
                                 '/community/posts/1/state','/community/posts/1/report','/community/posts/1/moderate'])
def test_unauthenticated_writes_fail(client, path):
    assert post(client,path,{}).status_code in (401,404)


@pytest.mark.parametrize('query', ['place=unknown','kind=unknown','mine=bad','page=0',
                                 'page=-1','page=NaN','page=1000000','q='+'x'*121])
def test_bad_feed_filters(client, query):
    assert client.get('/community?'+query).status_code == 400


def test_feed_places_search_unicode_mine_and_pagination(client, app):
    with app.app_context():
        assert seed_community_demo() == 13
        assert seed_community_demo() == 0
        db = get_db()
        for number in range(6):
            db.execute('INSERT INTO community_posts(author_id,submission_token,place,kind,title,body) '
                       "VALUES(1,?,'trolla','discussion',?,'Fiktiv tekst')", (f'test-{number}',f'Sidetest {number}'))
    assert 'side1 av2' not in client.get('/community').text
    first = client.get('/community')
    assert 'side 1 av 2' in first.text
    assert first.text.count('class="community-card"') == 12
    assert 'page=2' in first.text and 'Neste side' in first.text
    second = client.get('/community?page=2')
    assert second.text.count('class="community-card"') == 2
    assert 'Fiktiv æ' not in first.text
    assert 'Naboprat i Tromsø' in client.get('/community?place=tromso&q=TROMSØ').text
    assert 'Naboprat i Tromsø' not in first.text
    assert client.get('/community?mine=1').status_code == 401
    login(client,'bjorn')
    own = client.get('/community?mine=1')
    assert 'En hjelpende hånd' in own.text and 'Hva savner vi' not in own.text


def test_rate_limit_and_readonly_feed(client, app):
    login(client)
    for _ in range(5):
        create(client)
    assert post(client,'/community/new',draft(client)).status_code == 429
    with app.app_context():
        db = get_db()
        assert db.execute('SELECT COUNT(*) FROM community_posts').fetchone()[0] == 5
        assert db.execute('SELECT COUNT(*) FROM community_activity').fetchone()[0] == 5
    assert client.get('/community').status_code == 200


def test_shared_public_demo_forces_community_off(tmp_path):
    app = create_app({'TESTING':True,'SECRET_KEY':'only-test','PUBLIC_DEMO':True,
                      'COMMUNITY_ENABLED':True,'COMMUNITY_MODERATORS':(1,),
                      'DATABASE':str(tmp_path/'public.sqlite'), 'UPLOAD_FOLDER':str(tmp_path/'uploads')})
    client = app.test_client()
    assert app.config['COMMUNITY_ENABLED'] is False
    assert 'Nabolaget' not in client.get('/').text
    assert client.get('/community').status_code == 404
    login(client)
    assert post(client,'/community/new',{'title':'Public wrong'}).status_code == 404
    assert client.get('/community/moderation').status_code == 404
    with app.app_context():
        assert not get_db().execute('SELECT * FROM community_posts').fetchall()


def test_errors_keep_reply_and_private_offer_drafts(client, app):
    login(client)
    chat = create(client)
    job = create(client,kind='job')
    login(client,'bjorn')
    response = post(client,f'/community/posts/{chat}/reply',reply_data(client,chat,'x'*1001))
    assert response.status_code == 400 and 'role="alert"' in response.text and 'x'*1001 in response.text
    response = post(client,f'/community/posts/{job}/offer',{'body':'Keep-private-draft-æøå','amount':'bad'})
    assert response.status_code == 400 and 'Keep-private-draft-æøå' in response.text
    assert 'value="bad"' in response.text
    with app.app_context():
        assert not get_db().execute('SELECT * FROM community_replies').fetchall()
        assert not get_db().execute('SELECT * FROM community_offers').fetchall()


def test_moderator_can_review_hidden_public_content_not_private_quotes(client, app):
    login(client,'bjorn')
    post_id = create(client,kind='job',body='Public-description-to-moderate')
    login(client,'celine')
    assert post(client,f'/community/posts/{post_id}/offer',{'body':'Quote-never-for-moderator','amount':'99'}).status_code == 302
    assert client.get(f'/community/moderation/posts/{post_id}').status_code == 403
    app.config['COMMUNITY_MODERATORS'] = (1,)
    login(client)
    assert post(client,f'/community/posts/{post_id}/moderate',{'action':'hide'}).status_code == 302
    assert client.get(f'/community/posts/{post_id}').status_code == 404
    response = client.get(f'/community/moderation/posts/{post_id}')
    assert response.status_code == 200 and 'Public-description-to-moderate' in response.text
    assert 'Quote-never-for-moderator' not in response.text and '99,00 kr' not in response.text
