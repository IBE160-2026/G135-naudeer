import io
from pathlib import Path

import pytest

from conftest import login, png, post
from trolladel.catalogue import get_item, item_images
from trolladel.db import get_db, init_db
from trolladel.demo_data import demo_font, demo_image, ITEMS, refresh_demo_images


def fields(**extra):
    return {'title': 'Ærlig øvelse på Trolla', 'description': 'Æ, ø og å. ÆØÅ æøå. Fiktiv test.',
            'condition': 'Så å si ny', 'area': 'Trøndelag', **extra}


def pictures(app, item_id):
    with app.app_context():
        return item_images(get_item(item_id))


@pytest.mark.parametrize('number', [1, 3, 6])
def test_create_multiple_unicode_and_serve(client, app, number):
    login(client)
    response = post(client, '/items/new', fields(images=[(png(), f'øvelse-{i}.png') for i in range(number)]))
    assert response.status_code == 302
    files = pictures(app, 2)
    assert len(files) == number and len(set(files)) == number
    page = client.get('/items/2')
    assert 'Ærlig øvelse på Trolla' in page.text
    assert 'ÆØÅ æøå' in page.text and 'Trøndelag' in page.text
    assert 'Bilde 1 av ' + str(number) in page.text
    assert 'data-saved-draft-key="1:/items/new"' in page.text
    assert 'data-saved-draft-key' not in client.get('/items/2').text
    assert page.content_type == 'text/html; charset=utf-8'
    for name in files:
        assert client.get('/images/' + name).status_code == 200
    assert 'Ærlig øvelse på Trolla' in client.get('/?q=ÆRLIG&area=TRØNDELAG').text
    response = post(client, '/items/2/edit', fields(title='Sørøya – blåbær'))
    assert response.status_code == 302
    assert pictures(app, 2) == files
    assert 'Sørøya – blåbær' in client.get('/items/2').text


def test_append_replace_preserve_cover_and_old_data(client, app):
    login(client)
    old = pictures(app, 1)
    assert post(client, '/items/1/edit', fields(images=[(png(), 'a.png'), (png(), 'b.png')])).status_code == 302
    appended = pictures(app, 1)
    assert appended[:1] == old and len(appended) == 3
    assert post(client, '/items/1/edit', fields(replace_images='1', images=[(png(), 'c.png'), (png(), 'd.png')])).status_code == 302
    replaced = pictures(app, 1)
    assert len(replaced) == 2 and not set(appended).intersection(replaced)
    for name in appended:
        assert (Path(app.config['UPLOAD_FOLDER']) / name).is_file()
        assert client.get('/images/' + name).status_code == 404
    with app.app_context():
        init_db()
        assert item_images(get_item(1)) == replaced


@pytest.mark.parametrize('kind', ['seven', 'append-seven', 'invalid-second', 'large-second', 'replace-empty'])
def test_failed_batch_atomic_and_fields_kept(client, app, kind):
    login(client)
    before = set(Path(app.config['UPLOAD_FOLDER']).iterdir())
    old = pictures(app, 1)
    path = '/items/new'
    if kind == 'seven':
        data = fields(images=[(png(), f'{i}.png') for i in range(7)])
    elif kind == 'append-seven':
        path = '/items/1/edit'
        data = fields(images=[(png(), f'{i}.png') for i in range(6)])
    elif kind == 'replace-empty':
        path = '/items/1/edit'
        data = fields(replace_images='1')
    else:
        raw = b'not png' if kind == 'invalid-second' else b'x' * (5 * 1024 * 1024 + 1)
        data = fields(images=[(png(), 'valid.png'), (io.BytesIO(raw), 'invalid.png')])
    response = post(client, path, data)
    assert response.status_code == 400
    assert 'Ærlig øvelse på Trolla' in response.text and 'ÆØÅ æøå' in response.text
    assert set(Path(app.config['UPLOAD_FOLDER']).iterdir()) == before
    assert pictures(app, 1) == old
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM items').fetchone()[0] == 1
        assert get_db().execute('SELECT COUNT(*) FROM item_images').fetchone()[0] == 0


def test_non_owner_cannot_add_images(client, app):
    login(client, 'bjorn')
    assert post(client, '/items/1/edit', fields(images=[(png(), 'a.png')])).status_code == 403
    assert len(pictures(app, 1)) == 1


def test_old_six_megabyte_error_now_keeps_fields(client):
    login(client)
    response = post(client, '/items/new', fields(images=[(io.BytesIO(b'x' * (6 * 1024 * 1024 + 1)), 'big.png')]))
    assert response.status_code == 400  # parser accepts it; per-file validation returns form
    assert '5 MiB' in response.text and 'Ærlig øvelse på Trolla' in response.text


def test_font_has_distinct_norwegian_glyphs():
    font = demo_font(32)
    missing = list(font.getmask(chr(0x10ffff)))
    masks = [list(font.getmask(character)) for character in 'æøåÆØÅ']
    assert all(mask != missing for mask in masks)
    assert len({bytes(mask) for mask in masks}) == 6


def test_card_repair_only_known_unchanged_bytes(app):
    with app.app_context():
        db = get_db()
        root = Path(app.config['UPLOAD_FOLDER'])
        for index in range(3):
            title, category, _, _ = ITEMS[index]
            name = f'trolladel-fictional-v1-{index+1:02d}.png'
            raw = demo_image(title, category, index, legacy=True) if index < 2 else b'user changed file'
            (root / name).write_bytes(raw)
            db.execute('INSERT INTO items(owner_id,title,description,condition,area,image,category) VALUES(1,?,?,?,?,?,?)',
                       (title if index != 1 else 'User changed title', 'Demo', 'Bra', 'Trolla', name, category))
        assert refresh_demo_images() == 1
        assert refresh_demo_images() == 0
        assert db.execute('SELECT image FROM items WHERE id=2').fetchone()[0] == 'trolladel-fictional-v2-01.png'
        assert db.execute('SELECT image FROM items WHERE id=3').fetchone()[0] == 'trolladel-fictional-v1-02.png'
        assert db.execute('SELECT image FROM items WHERE id=4').fetchone()[0] == 'trolladel-fictional-v1-03.png'
        assert (root / 'trolladel-fictional-v1-01.png').is_file()
        assert (root / 'trolladel-fictional-v1-03.png').read_bytes() == b'user changed file'
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []


def test_package_contains_font_and_license(tmp_path):
    import zipfile
    from deploy.package_demo import package
    with zipfile.ZipFile(package(tmp_path / 'gallery.zip')) as archive:
        assert 'trolladel/static/fonts/DejaVuSans.ttf' in archive.namelist()
        assert b'Bitstream' in archive.read('trolladel/static/fonts/LICENSE.txt')
