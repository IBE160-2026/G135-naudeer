import sqlite3
from pathlib import Path

import pytest
from PIL import Image
from werkzeug.security import check_password_hash

from trolladel.db import get_db
from trolladel.catalogue_demo import EXTRA_ITEMS, add_catalogue_examples
from trolladel.demo_data import AREAS, ITEMS, NAMES, add_demo_data
from trolladel.discovery import CATEGORIES, map_groups


def test_demo_manifest():
    assert len(NAMES) == 30 and len(set(NAMES)) == 30
    assert len(ITEMS) == 80 and len({item[0] for item in ITEMS}) == 80
    assert {item[1] for item in (*ITEMS, *EXTRA_ITEMS)} == set(CATEGORIES)
    assert any(price == 0 for _, _, price, _ in ITEMS)
    assert any(price > 0 for _, _, price, _ in ITEMS)
    assert len(AREAS) == 12


def test_import_preserves_data_and_is_idempotent(app, client):
    with app.app_context():
        db = get_db()
        before_users = [tuple(row) for row in db.execute('SELECT * FROM users')]
        before_items = [tuple(row) for row in db.execute('SELECT * FROM items')]
        assert add_demo_data() == (30, 80)
        assert [tuple(row) for row in db.execute('SELECT * FROM users WHERE id<=3')] == before_users
        assert [tuple(row) for row in db.execute('SELECT * FROM items WHERE id=1')] == before_items
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 33
        assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 81
        people = db.execute("SELECT * FROM users WHERE username LIKE 'demo%'").fetchall()
        assert len(people) == 30
        assert all(person['contact'].endswith('@example.invalid') and 'fiktiv' in person['name'] for person in people)
        assert check_password_hash(people[0]['password_hash'], 'Demo26!')
        items = db.execute('SELECT * FROM items WHERE id>1').fetchall()
        assert len({item['owner_id'] for item in items}) == 30
        assert all('FIKTIV' in item['description'] and 'fiktiv' in item['area'] for item in items)
        assert len(map_groups(items)) == 12
        images = list(Path(app.config['UPLOAD_FOLDER']).glob('trolladel-fictional-v1-*.png'))
        assert len(images) == 80
        for path in images:
            with Image.open(path) as image:
                assert image.size == (800, 520) and image.format == 'PNG'
                image.verify()
        assert add_demo_data() == (0, 0)
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 33
        assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 81
        assert len(list(Path(app.config['UPLOAD_FOLDER']).glob('trolladel-fictional-v1-*.png'))) == 80
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
    text = client.get('/?q=gitar&area=Trolla').text
    assert 'Akustisk gitar' in text
    assert client.get('/images/trolladel-fictional-v1-01.png').status_code == 200
    assert client.get('/?q=Elbil&mode=rental&max_price=650').status_code == 200


def test_catalogue_expansion_preserves_edits_and_filters_new_categories(app, client):
    with app.app_context():
        db = get_db()
        add_demo_data()
        db.execute("UPDATE items SET title='Min egen gitar' WHERE title='Elektrisk gitar'")
        before = db.execute("SELECT * FROM items WHERE title='Min egen gitar'").fetchone()
        assert add_catalogue_examples() == (12, 18)
        assert add_catalogue_examples() == (0, 0)
        assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 93
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 33
        assert db.execute('SELECT * FROM items WHERE id=?', (before['id'],)).fetchone() == before
        guitar = db.execute("SELECT category,image FROM items WHERE title='Akustisk gitar'").fetchone()
        assert guitar['category'] == 'music'
        assert guitar['image'].startswith('trolladel-fictional-category-')
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []

    filtered = client.get('/?category=music&area=Trolla&mode=rental')
    assert filtered.status_code == 200
    assert 'Karaokesett' in filtered.text
    assert 'Akustisk gitar' not in filtered.text
    assert 'Hagevalse' not in filtered.text
    assert 'area=Trolla&amp;mode=rental' in filtered.text
    assert 'aria-current="page">Musikk og lyd' in filtered.text
    assert client.get('/images/trolladel-fictional-extra-02.png').status_code == 200


def test_existing_username_aborts_without_changes(app):
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO users(username,name,password_hash,contact) VALUES('demo15','Existing','untouched','existing@example.invalid')")
        with pytest.raises(sqlite3.IntegrityError):
            add_demo_data()
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 4
        assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 1
        assert db.execute("SELECT name FROM users WHERE username='demo15'").fetchone()[0] == 'Existing'


def test_image_failure_rolls_back_and_removes_only_new_files(app, monkeypatch):
    import trolladel.demo_data as module
    original = module.demo_image

    def fail(title, category, number):
        result = original(title, category, number)
        if number == 3:
            raise OSError('Simulated image save failure')
        return result

    monkeypatch.setattr(module, 'demo_image', fail)
    with app.app_context():
        db = get_db()
        with pytest.raises(OSError):
            add_demo_data()
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 3
        assert db.execute('SELECT COUNT(*) FROM items').fetchone()[0] == 1
        assert not list(Path(app.config['UPLOAD_FOLDER']).glob('trolladel-fictional-v1-*.png'))
        assert (Path(app.config['UPLOAD_FOLDER']) / 'demo-drill.png').exists()


def test_existing_image_is_never_overwritten(app):
    with app.app_context():
        uploads = Path(app.config['UPLOAD_FOLDER'])
        path = uploads / 'trolladel-fictional-v1-03.png'
        path.write_bytes(b'existing-upload')
        with pytest.raises(FileExistsError):
            add_demo_data()
        assert path.read_bytes() == b'existing-upload'
        assert not (uploads / 'trolladel-fictional-v1-01.png').exists()
        assert get_db().execute('SELECT COUNT(*) FROM users').fetchone()[0] == 3
        assert get_db().execute('SELECT COUNT(*) FROM items').fetchone()[0] == 1
