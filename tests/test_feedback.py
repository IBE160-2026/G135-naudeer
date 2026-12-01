import pytest

from trolladel.db import get_db, init_db
from conftest import login


def submit(client, **fields):
    client.get('/feedback')
    with client.session_transaction() as session:
        data = {'csrf_token': session['csrf'], 'submission_token': session['feedback_submission'],
                'rating': '4', 'worked': 'Enkelt å finne ting', 'improve': ''}
    data.update(fields)
    return client.post('/feedback', data=data)


def test_anonymous_feedback_persists_but_is_not_public(client, app):
    assert client.get('/feedback').status_code == 200
    response = submit(client, worked='Private tester notes')
    assert response.status_code == 302 and response.headers['Location'] == '/feedback/thanks'
    with app.app_context():
        row = get_db().execute('SELECT * FROM feedback').fetchone()
        assert row['rating'] == 4 and row['worked'] == 'Private tester notes'
        init_db()
        assert get_db().execute('SELECT COUNT(*) FROM feedback').fetchone()[0] == 1
    for path in ('/feedback', '/', '/feedback/thanks'):
        assert 'Private tester notes' not in app.test_client().get(path).text
    assert client.get('/feedback/1').status_code == 404


@pytest.mark.parametrize('fields', [{'rating':'6'}, {'rating':'<script>'},
                                  {'worked':'x'*1001}, {'worked':'', 'improve':' '}])
def test_feedback_validation(client, app, fields):
    assert submit(client, **fields).status_code == 400
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM feedback').fetchone()[0] == 0


def test_feedback_csrf_token_and_escaping(client, app):
    assert client.post('/feedback', data={'rating':'4'}).status_code == 400
    assert submit(client, submission_token='forged').status_code == 400
    response = submit(client, rating='0', worked='<script>alert(1)</script>')
    assert '&lt;script&gt;' in response.text and '<script>alert(1)</script>' not in response.text


def test_duplicate_submit_is_idempotent_and_rate_limit_is_persistent(client, app):
    assert submit(client).status_code == 302
    assert submit(client).status_code == 302
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM feedback').fetchone()[0] == 1
    for _ in range(4):
        client.get('/feedback/thanks')
        assert submit(client).status_code == 302
    client.get('/feedback/thanks')
    assert submit(client).status_code == 429
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM feedback').fetchone()[0] == 5


def test_parallel_read_only_image_does_not_refresh_old_session_cookie(client):
    login(client)
    assert 'Set-Cookie' not in client.get('/images/demo-drill.png').headers
    assert client.get('/feedback').status_code == 200
    assert 'Set-Cookie' not in client.get('/images/demo-drill.png').headers
    assert submit(client).status_code == 302
