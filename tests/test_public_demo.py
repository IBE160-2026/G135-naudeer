import pytest

from trolladel.public_demo import create_public_demo
from trolladel.db import get_db


def test_hosted_data_and_secret_are_separate(app, tmp_path):
    public = create_public_demo(data_path=tmp_path / 'shared', hostname='demo.eu.pythonanywhere.com')
    assert public.config['DATABASE'] != app.config['DATABASE']
    assert public.config['UPLOAD_FOLDER'] != app.config['UPLOAD_FOLDER']
    assert public.config['SECRET_KEY'] != app.config['SECRET_KEY']
    assert public.config['SESSION_COOKIE_SECURE']
    assert public.config['SESSION_COOKIE_NAME'] != app.config['SESSION_COOKIE_NAME']
    with public.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM items').fetchone()[0] == 1
        assert get_db().execute('SELECT COUNT(*) FROM feedback').fetchone()[0] == 0
    client = public.test_client()
    assert client.get('/', base_url='https://evil.example').status_code == 400
    response = client.get('/', base_url='https://demo.eu.pythonanywhere.com')
    assert response.status_code == 200
    assert response.headers['X-Robots-Tag'] == 'noindex, nofollow, noarchive'
    assert 'kontoene deles av testere' in response.text
    assert 'Secure;' in response.headers['Set-Cookie']


@pytest.mark.parametrize('hostname', ['', 'https://demo.example', 'demo.example/path', 'a b.example', 'localhost'])
def test_hosted_domain_required(tmp_path, monkeypatch, hostname):
    monkeypatch.delenv('TROLLADEL_PUBLIC_HOST', raising=False)
    with pytest.raises(ValueError):
        create_public_demo(data_path=tmp_path / 'unused', hostname=hostname)


def test_local_instance_cannot_be_reused(monkeypatch):
    from pathlib import Path
    import trolladel
    with pytest.raises(ValueError):
        create_public_demo(data_path=Path(trolladel.__file__).resolve().parents[1] / 'instance', hostname='demo.example')


def test_source_package_excludes_runtime_and_retains_license(tmp_path):
    import zipfile
    from deploy.package_demo import package
    output = package(tmp_path / 'source.zip')
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        assert 'trolladel/static/vendor/leaflet/LICENSE' in names
        assert 'trolladel/public_demo.py' in names and 'deploy/wsgi.py' in names
        assert all(name.startswith(('trolladel/', 'deploy/')) for name in names)
        assert all(not any(part in name.split('/') for part in ('.git', 'instance', '__pycache__', 'sources')) for name in names)
        assert not any(name.endswith(('.sqlite', '.pyc', '.env')) for name in names)
    with pytest.raises(FileExistsError):
        package(output)
