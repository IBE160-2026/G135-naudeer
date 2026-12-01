from datetime import date
import io
from pathlib import Path

import pytest
from PIL import Image

from trolladel import create_app


def pytest_configure(config):
    # Keep test artifacts in the ignored workspace, including in restricted Windows runtimes.
    (Path(__file__).resolve().parents[1] / 'instance').mkdir(exist_ok=True)


@pytest.fixture
def clock():
    return {'today': date(2026, 10, 10)}


@pytest.fixture
def app(tmp_path, clock):
    return create_app({'TESTING': True, 'SECRET_KEY': 'test-only-secret',
                       'DATABASE': str(tmp_path / 'test.sqlite'),
                       'UPLOAD_FOLDER': str(tmp_path / 'uploads'),
                       'TODAY': lambda: clock['today']})


@pytest.fixture
def client(app):
    return app.test_client()


def csrf(client):
    client.get('/')
    with client.session_transaction() as session:
        return session['csrf']


def post(client, path, data=None, **kwargs):
    values = {'csrf_token': csrf(client)}
    values.update(data or {})
    return client.post(path, data=values, **kwargs)


def login(client, username='astrid'):
    response = post(client, '/login', {'username': username, 'password': 'Demo26!'})
    assert response.status_code == 302


def request_loan(client, start='2026-10-10', end='2026-10-12'):
    response = post(client, '/items/1/request', {'start_date': start, 'end_date': end})
    assert response.status_code == 302
    return int(response.headers['Location'].rsplit('/', 1)[1])


def png():
    stream = io.BytesIO()
    Image.new('RGB', (12, 12), 'green').save(stream, 'PNG')
    stream.seek(0)
    return stream
