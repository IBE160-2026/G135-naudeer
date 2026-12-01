import sqlite3
from pathlib import Path

import pytest

from conftest import login, png, post, request_loan
from trolladel import create_app
from trolladel.db import get_db, init_db
from trolladel.pricing import daily_price, money


@pytest.mark.parametrize('amount,expected', [('50', 5000), ('50,25', 5025), ('0.01', 1), ('99999,99', 9999999)])
def test_exact_price(amount, expected):
    assert daily_price('rental', amount) == expected
    assert daily_price('free', amount) == 0


@pytest.mark.parametrize('amount', ['', '0', '-5', 'NaN', 'Infinity', '1e2', '50,123', '100000', '1 000', '+5'])
def test_invalid_price(amount):
    with pytest.raises(ValueError):
        daily_price('rental', amount)


def set_price(client, amount='50,25', mode='rental'):
    return post(client, '/items/1/edit', {'title': 'Drill', 'description': 'Fiktiv',
        'condition': 'God', 'area': 'Trolla', 'sharing_mode': mode, 'daily_price': amount})


def rental_request(client, start='2026-10-10', end='2026-10-12', rate='5025', **extra):
    values = {'start_date': start, 'end_date': end, 'quoted_start': start,
              'quoted_end': end, 'quoted_rate': rate}
    values.update(extra)
    return post(client, '/items/1/request', values)


def test_price_form_validation_creation_and_free_switch(client, app):
    login(client)
    assert set_price(client).status_code == 302
    assert '50,25 kr per dag' in client.get('/').text
    page = client.get('/items/1/edit').text
    assert 'value="rental" selected' in page and 'value="50,25"' in page
    assert set_price(client, 'bad').status_code == 400
    assert set_price(client, '50', 'wrong').status_code == 400
    with app.app_context():
        assert get_db().execute('SELECT daily_price_ore FROM items WHERE id=1').fetchone()[0] == 5025
    result = post(client, '/items/new', {'title': 'Sag', 'description': 'Fiktiv', 'condition': 'God',
        'area': 'Trolla', 'image': (png(), 'sag.png'), 'sharing_mode': 'rental', 'daily_price': '20.10'})
    assert result.status_code == 302
    assert '20,10 kr per dag' in client.get(result.headers['Location']).text
    assert set_price(client, '', 'free').status_code == 302
    assert 'Gratis utlån · 0 kr' in client.get('/items/1').text


@pytest.mark.parametrize('end,days,total', [('2026-10-10', 1, 5025), ('2026-10-12', 3, 15075)])
def test_quote_confirmation_and_frozen_price(client, app, end, days, total):
    login(client)
    assert set_price(client).status_code == 302
    login(client, 'bjorn')
    preview = rental_request(client, end=end, preview='1')
    assert preview.status_code == 200
    assert f'{days} kalenderdag' in preview.text and money(total) in preview.text
    assert 'Bekreft pris og send leieforespørsel' in preview.text
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM loans').fetchone()[0] == 0
    result = rental_request(client, end=end, total_price_ore='1', daily_price_ore='1')
    assert result.status_code == 302
    loan_id = int(result.headers['Location'].rsplit('/', 1)[1])
    login(client)
    assert set_price(client, '99').status_code == 302
    assert post(client, f'/loans/{loan_id}/accept').status_code == 302
    assert post(client, f'/loans/{loan_id}/collect').status_code == 302
    login(client, 'bjorn')
    assert post(client, f'/loans/{loan_id}/report_return').status_code == 302
    login(client)
    assert post(client, f'/loans/{loan_id}/return').status_code == 302
    with app.app_context():
        loan = get_db().execute('SELECT * FROM loans WHERE id=?', (loan_id,)).fetchone()
        assert (loan['daily_price_ore'], loan['total_price_ore'], loan['state']) == (5025, total, 'RETURNED')
    assert money(total) in client.get(f'/loans/{loan_id}').text
    assert money(total) in client.get('/loans').text
    login(client, 'celine')
    assert client.get(f'/api/loans/{loan_id}').status_code == 404


def test_unconfirmed_changed_price_or_dates_require_new_confirmation(client, app):
    login(client)
    set_price(client)
    login(client, 'bjorn')
    assert post(client, '/items/1/request', {'start_date': '2026-10-10', 'end_date': '2026-10-12'}).status_code == 409
    assert rental_request(client, quoted_end='2026-10-11').status_code == 409
    login(client)
    set_price(client, '75')
    login(client, 'bjorn')
    changed = rental_request(client)
    assert changed.status_code == 409 and '225,00 kr' in changed.text
    with app.app_context():
        assert get_db().execute('SELECT COUNT(*) FROM loans').fetchone()[0] == 0
    assert rental_request(client, rate='7500').status_code == 302
    assert post(client, '/loans/1/cancel').status_code == 302
    with app.app_context():
        assert get_db().execute('SELECT state FROM loans WHERE id=1').fetchone()[0] == 'CANCELLED'


def test_free_loan_remains_free_when_listing_becomes_paid(client, app):
    login(client, 'bjorn')
    loan_id = request_loan(client)
    login(client)
    set_price(client)
    with app.app_context():
        loan = get_db().execute('SELECT * FROM loans WHERE id=?', (loan_id,)).fetchone()
        assert loan['daily_price_ore'] == loan['total_price_ore'] == 0
    assert 'Gratis utlån · 0 kr' in client.get(f'/loans/{loan_id}').text


def test_legacy_database_upgrade_preserves_records_and_is_repeatable(tmp_path):
    path = tmp_path / 'legacy.sqlite'
    # Build the exact previous schema, before the new additive columns.
    schema = Path('trolladel/schema.sql').read_text(encoding='utf-8')
    schema = schema.replace(',\n daily_price_ore INTEGER NOT NULL DEFAULT 0 CHECK(daily_price_ore BETWEEN 0 AND 9999999)', '')
    schema = schema.replace(',\n total_price_ore INTEGER NOT NULL DEFAULT 0 CHECK(total_price_ore >= 0)', '')
    with sqlite3.connect(path) as db:
        db.executescript(schema)
        db.execute("INSERT INTO users VALUES(7,'legacy','Behold navn','hash','legacy@example.invalid')")
        db.execute("INSERT INTO items VALUES(9,7,'Behold ting','Tekst','Bra','Trolla','old.png')")
        db.execute("INSERT INTO loans VALUES(11,9,7,'2026-10-10','2026-10-12','RETURNED')")
        db.execute("INSERT INTO events(id,loan_id,actor_id,action) VALUES(13,11,7,'return')")
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test', 'DATABASE': str(path),
                      'UPLOAD_FOLDER': str(tmp_path / 'uploads')})
    with app.app_context():
        init_db()
        db = get_db()
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 1
        assert db.execute('SELECT title,daily_price_ore FROM items').fetchone()[:] == ('Behold ting', 0)
        assert db.execute('SELECT id,state,daily_price_ore,total_price_ore FROM loans').fetchone()[:] == (11, 'RETURNED', 0, 0)
        assert db.execute('SELECT id,action FROM events').fetchone()[:] == (13, 'return')
