"""Login remembers navigation, not permissions or pending mutations."""
import html
import re
from urllib.parse import parse_qs, urlencode, urlsplit

import pytest

from conftest import csrf, login, post, request_loan
from trolladel import create_app
from trolladel.db import get_db


def sign_in(client, destination, **changes):
    values = {'username': 'bjorn', 'password': 'Demo26!', 'next': destination}
    values.update(changes)
    return post(client, '/login', values)


@pytest.mark.parametrize('destination', [
    '/', '/?favorites=1&q=drill', '/items/1?start_date=2026-10-10&end_date=2026-10-12',
    '/items/new', '/items/1/edit', '/loans', '/loans/1', '/messages', '/messages/1',
    '/community/?place=tromso&kind=discussion&q=TROMS%C3%98&mine=1&page=2',
    '/community/new?place=molde', '/community/posts/1',
])
def test_allowed_navigation_round_trip(client, destination):
    response = sign_in(client, destination)
    assert response.status_code == 302
    actual, expected = urlsplit(response.headers['Location']), urlsplit(destination)
    assert actual.path == expected.path and not actual.netloc
    assert parse_qs(actual.query) == parse_qs(expected.query)


@pytest.mark.parametrize('destination', [
    'https://evil.example/', '//evil.example/', '///evil.example/',
    '/\\evil.example/', '/%2f%2fevil.example/', '/%252f%252fevil.example/',
    '/community/../login', '/community/posts/1#fragment', '/login', '/logout',
    '/api/loans/1', '/images/example.png', '/items/1/request',
    '/community/posts/1/moderate', '/community/moderation', '/does-not-exist',
    '/?next=https://evil.example', '/?q=one&q=two', '/?q=%0d%0aLocation:evil',
    '/?q=%09evil', '/?q=%5cevil', '/?q=%FF', '/?q=' + 'x'*2001,
    ' /community/', '/community/\n',
])
def test_unsafe_or_unlisted_destinations_fall_back(client, destination):
    assert sign_in(client, destination).headers['Location'] == '/'


def test_login_form_preserves_safe_target_and_failed_draft(client):
    destination = '/community/?place=tromso&q=æøå'
    page = client.get('/login?' + urlencode({'next': destination}))
    assert page.status_code == 200
    assert 'action="/login"' in page.text and 'name="next"' in page.text
    assert 'place=tromso' in page.text and 'q=%C3%A6%C3%B8%C3%A5' in page.text
    failed = sign_in(client, destination, password='wrong')
    assert failed.status_code == 400 and 'Brukernavn eller passord er feil' in failed.text
    assert 'place=tromso' in failed.text and 'value="bjorn"' in failed.text
    assert 'value="wrong"' not in failed.text
    assert 'Ingen forespørsel eller kommentar sendes automatisk' in failed.text


def test_login_links_preserve_page_context_and_date_query(client):
    community = client.get('/community/?place=tromso&kind=discussion')
    assert 'next=/community/?place%3Dtromso%26kind%3Ddiscussion' in community.text
    item = client.get('/items/1?start_date=2026-10-10&end_date=2026-10-12')
    assert 'next=/items/1?start_date%3D2026-10-10%26end_date%3D2026-10-12' in item.text
    protected = client.get('/community/new?place=molde')
    assert protected.status_code == 401
    assert 'next=/community/new?place%3Dmolde' in protected.text


def test_login_still_requires_csrf_and_rotates_session(client):
    old_csrf = csrf(client)
    assert client.post('/login', data={'username':'bjorn', 'password':'Demo26!',
                                     'next':'/community/'}).status_code == 400
    with client.session_transaction() as session:
        session['community_post_token'] = 'old-draft-token'
    assert sign_in(client, '/community/').status_code == 302
    with client.session_transaction() as session:
        assert session['csrf'] != old_csrf and session['user_id'] == 2
        assert 'community_post_token' not in session


def test_navigation_does_not_replay_or_create_actions(client, app):
    assert sign_in(client, '/items/1?start_date=2026-10-10&end_date=2026-10-12',
                   body='not submitted', amount='100', state='OPEN').status_code == 302
    with app.app_context():
        for table in ('loans','messages','favorites','community_posts','community_replies',
                      'community_offers','community_reports','community_moderation'):
            assert get_db().execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] == 0


def test_return_target_does_not_bypass_loan_or_item_permissions(client, app):
    owner = app.test_client()
    login(owner)
    request_loan_client = app.test_client()
    login(request_loan_client, 'bjorn')
    loan_id = request_loan(request_loan_client)
    response = sign_in(client, f'/loans/{loan_id}', username='celine')
    assert response.status_code == 302
    assert client.get(response.headers['Location']).status_code in (403, 404)
    assert sign_in(client, '/items/1/edit', username='celine').status_code == 302
    assert client.get('/items/1/edit').status_code == 403


def test_disabled_public_community_cannot_be_return_target(tmp_path):
    app = create_app({'TESTING':True, 'PUBLIC_DEMO':True, 'SECRET_KEY':'isolated-test',
                      'DATABASE':str(tmp_path/'public.sqlite'),
                      'UPLOAD_FOLDER':str(tmp_path/'uploads')})
    client = app.test_client()
    assert sign_in(client, '/community/?place=trolla').headers['Location'] == '/'
    assert client.get('/community/').status_code == 404


def test_plain_login_keeps_existing_catalogue_destination(client):
    assert post(client, '/login', {'username':'bjorn','password':'Demo26!'}).headers['Location'] == '/'


def header_login_target(page):
    link = re.search(r'href="([^"]*login\?next=[^"]*)"', page.text)
    assert link
    return html.unescape(link.group(1))


@pytest.mark.parametrize('failed', [False, True])
def test_login_header_keeps_context_even_after_error(client, failed):
    destination = '/community/?place=tromso&kind=discussion'
    page = (sign_in(client,destination,password='wrong') if failed
            else client.get('/login?' + urlencode({'next':destination})))
    href = header_login_target(page)
    assert parse_qs(urlsplit(href).query)['next'] == [destination]
    reopened = client.get(href)
    assert parse_qs(urlsplit(header_login_target(reopened)).query)['next'] == [destination]


def test_login_header_does_not_nest_login_or_accept_external_target(client):
    page = client.get('/login?' + urlencode({'next':'https://evil.example/'}))
    href = header_login_target(page)
    assert parse_qs(urlsplit(href).query)['next'] == ['/']
    assert 'evil.example' not in href and 'next=/login' not in href
