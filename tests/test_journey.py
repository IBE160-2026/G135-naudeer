from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html.parser import HTMLParser
import io
from pathlib import Path
import threading

import pytest
from PIL import Image, PngImagePlugin

from trolladel.db import connect, get_db, init_db
from trolladel.loans import LoanError, transition
from conftest import csrf, login, png, post, request_loan


class RenderedPage(HTMLParser):
    """Inspect actual destinations, fields, image URLs and loan list groups."""
    def __init__(self, html):
        super().__init__()
        self.forms = []
        self.images = []
        self.groups = {}
        self.form = None
        self.in_heading = False
        self.heading = ''
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == 'form':
            self.form = {'action': attributes.get('action', ''),
                         'method': attributes.get('method', 'get'), 'fields': {}, 'buttons': 0}
        elif tag == 'input' and self.form is not None and attributes.get('name'):
            self.form['fields'][attributes['name']] = attributes.get('value', '')
        elif tag == 'button' and self.form is not None:
            self.form['buttons'] += 1
        elif tag == 'img':
            self.images.append(attributes['src'])
        elif tag == 'h2':
            self.in_heading = True
            self.heading = ''
        elif tag == 'a' and attributes.get('class') == 'loan-row':
            self.groups.setdefault(self.heading, []).append(attributes['href'])

    def handle_data(self, data):
        if self.in_heading:
            self.heading += data

    def handle_endtag(self, tag):
        if tag == 'form' and self.form is not None:
            self.forms.append(self.form)
            self.form = None
        elif tag == 'h2':
            self.in_heading = False
            self.groups.setdefault(self.heading, [])


def rendered_loan_forms(client, loan_id, expected):
    response = client.get(f'/loans/{loan_id}')
    assert response.status_code == 200
    forms = {form['action'].rsplit('/', 1)[1]: form
             for form in RenderedPage(response.text).forms
             if form['action'].startswith(f'/loans/{loan_id}/')}
    assert set(forms) == set(expected)
    with client.session_transaction() as session:
        for form in forms.values():
            assert form['method'] == 'post' and form['buttons'] == 1
            assert form['fields']['csrf_token'] == session['csrf']
    return forms


def submit_rendered(client, form):
    response = client.post(form['action'], data=form['fields'])
    assert response.status_code == 302
    assert client.get(response.headers['Location']).status_code == 200


def count(app, table):
    with app.app_context():
        return get_db().execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]


def loan_state(app, loan_id):
    with app.app_context():
        return get_db().execute('SELECT state FROM loans WHERE id=?', (loan_id,)).fetchone()[0]


def test_r01_login_logout_csrf_and_headers(client, app):
    assert post(client, '/items/new').status_code == 401
    assert client.post('/login', data={'username': 'astrid', 'password': 'Demo26!'}).status_code == 400
    assert client.post('/login', data={'csrf_token': 'ugyldig-æ', 'username': 'astrid', 'password': 'Demo26!'}).status_code == 400
    assert post(client, '/login', {'username': 'astrid', 'password': 'wrong'}).status_code == 400
    assert client.get('/loans').status_code == 401
    old_token = csrf(client)
    login(client)
    assert csrf(client) != old_token
    response = client.get('/loans')
    assert response.status_code == 200
    assert response.headers['Cache-Control'] == 'no-store'
    assert "frame-ancestors 'none'" in response.headers['Content-Security-Policy']
    assert client.post('/logout').status_code == 400
    assert post(client, '/logout').status_code == 302
    assert client.get('/loans').status_code == 401
    assert count(app, 'loans') == 0


def test_r02_owner_and_forged_owner(client, app):
    login(client, 'bjorn')
    assert client.get('/items/1/edit').status_code == 403
    assert post(client, '/items/1/edit', {'owner_id': 2, 'title': 'Hacked'}).status_code == 403
    post(client, '/logout')
    login(client)
    data = {'title': 'Ny drill', 'description': 'Fiktiv', 'condition': 'Bra', 'area': 'Trolla', 'owner_id': 2}
    assert post(client, '/items/1/edit', data).status_code == 302
    with app.app_context():
        item = get_db().execute('SELECT * FROM items WHERE id=1').fetchone()
        assert item['title'] == 'Ny drill' and item['owner_id'] == 1


def test_r02_text_edit_preserves_image_replaced_after_initial_read(client, app, monkeypatch):
    from trolladel import catalogue
    login(client)
    original_get_item = catalogue.get_item

    def read_then_replace(item_id):
        stale = original_get_item(item_id)
        connection = connect(app.config['DATABASE'])
        try:
            connection.execute('UPDATE items SET image=? WHERE id=?', ('newer-image.png', item_id))
        finally:
            connection.close()
        return stale

    monkeypatch.setattr(catalogue, 'get_item', read_then_replace)
    response = post(client, '/items/1/edit', {'title':'Ny tekst','description':'Fiktiv','condition':'Bra','area':'Trolla'})
    assert response.status_code == 302
    with app.app_context():
        item = get_db().execute('SELECT title,image FROM items WHERE id=1').fetchone()
        assert item['title'] == 'Ny tekst' and item['image'] == 'newer-image.png'


def test_r02_zero_id_edit_is_not_creation(client, app):
    login(client)
    assert client.get('/items/0/edit').status_code == 404
    before = set(Path(app.config['UPLOAD_FOLDER']).iterdir())
    response = post(client, '/items/0/edit', {'title':'Ny','description':'Fiktiv','condition':'Bra','area':'Trolla','image':(png(),'valid.png')})
    assert response.status_code == 404
    assert count(app, 'items') == 1
    assert set(Path(app.config['UPLOAD_FOLDER']).iterdir()) == before


def test_http_405_preserves_allow_header(client):
    response = client.get('/logout')
    assert response.status_code == 405
    assert 'POST' in response.headers['Allow'].split(', ')
    assert response.mimetype == 'text/html'
    assert '405' in response.text


def test_r03_required_values_retained_no_partial_listing(client, app):
    login(client)
    response = post(client, '/items/new', {'title': 'Behold meg', 'description': 'Tekst', 'condition': 'Bra', 'area': ''})
    assert response.status_code == 400 and 'Behold meg' in response.text
    assert count(app, 'items') == 1
    assert post(client, '/items/new', {'title': 'Alt', 'description': 'Tekst', 'condition': 'Bra', 'area': 'Trolla'}).status_code == 400
    assert count(app, 'items') == 1


@pytest.mark.parametrize('start,end', [('2026-10-09','2026-10-11'), ('2026-10-12','2026-10-10'), ('2026-02-30','2026-10-12'), ('bad','2026-10-12'), ('20261010','2026-10-12')])
def test_r04_invalid_dates(client, app, start, end):
    login(client, 'bjorn')
    response = post(client, '/items/1/request', {'start_date': start, 'end_date': end})
    assert response.status_code == 400
    assert end in response.text
    assert count(app, 'loans') == 0


def test_r04_same_day_and_self_loan(client, app):
    login(client)
    assert post(client, '/items/1/request', {'start_date':'2026-10-10', 'end_date':'2026-10-10'}).status_code == 400
    post(client, '/logout')
    login(client, 'bjorn')
    loan_id = request_loan(client, '2026-10-10', '2026-10-10')
    assert loan_state(app, loan_id) == 'REQUESTED'


def test_r05_owner_only_and_acceptance_rechecks_dates(client, app, clock):
    login(client, 'bjorn')
    loan = request_loan(client)
    assert post(client, f'/loans/{loan}/accept').status_code == 403
    assert post(client, f'/loans/{loan}/decline').status_code == 403
    post(client, '/logout')
    login(client, 'celine')
    assert post(client, f'/loans/{loan}/accept', {'owner_id': 3}).status_code == 404
    post(client, '/logout')
    login(client)
    clock['today'] = date(2026, 10, 11)
    assert post(client, f'/loans/{loan}/accept').status_code == 400
    assert loan_state(app, loan) == 'REQUESTED'
    assert post(client, f'/loans/{loan}/decline').status_code == 302


@pytest.mark.parametrize('period', [('2026-10-10','2026-10-12'), ('2026-10-11','2026-10-11'), ('2026-10-12','2026-10-14'), ('2026-10-10','2026-10-15')])
def test_r06_concurrent_separate_connections(app, period):
    db = connect(app.config['DATABASE'])
    ids = []
    for start, end in [('2026-10-10','2026-10-12'), period]:
        ids.append(db.execute('INSERT INTO loans(item_id,borrower_id,start_date,end_date) VALUES(1,2,?,?)', (start,end)).lastrowid)
    db.close()
    barrier = threading.Barrier(2)

    def attempt(loan_id):
        connection = connect(app.config['DATABASE'])
        try:
            barrier.wait(timeout=5)
            try:
                transition(connection, loan_id, 1, 'accept', date(2026,10,10))
                return 'accepted'
            except LoanError as error:
                assert error.status == 409
                return 'conflict'
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(attempt, ids))
    assert sorted(results) == ['accepted', 'conflict']
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM loans WHERE state='ACCEPTED'").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM events WHERE action='accept'").fetchone()[0] == 1


def test_r06_pending_no_reservation_and_next_day(client, app):
    login(client, 'bjorn')
    first = request_loan(client)
    second = request_loan(client, '2026-10-13', '2026-10-15')
    third = request_loan(client)
    post(client, '/logout')
    login(client)
    assert post(client, f'/loans/{first}/accept').status_code == 302
    assert post(client, f'/loans/{second}/accept').status_code == 302
    assert post(client, f'/loans/{third}/accept').status_code == 409


@pytest.mark.parametrize('state,actor', [('REQUESTED','astrid'), ('REQUESTED','bjorn'), ('ACCEPTED','astrid'), ('ACCEPTED','bjorn')])
def test_r07_cancellation_releases_booking(client, app, state, actor):
    login(client, 'bjorn')
    first, second = request_loan(client), request_loan(client)
    post(client, '/logout')
    login(client)
    if state == 'ACCEPTED':
        assert post(client, f'/loans/{first}/accept').status_code == 302
    if actor == 'bjorn':
        post(client, '/logout')
        login(client, actor)
    assert post(client, f'/loans/{first}/cancel').status_code == 302
    post(client, '/logout')
    login(client)
    assert post(client, f'/loans/{second}/accept').status_code == 302
    assert loan_state(app, first) == 'CANCELLED'


def test_r08_full_journey_and_repeated_actions(client, app):
    login(client, 'bjorn')
    loan = request_loan(client)
    assert post(client, f'/loans/{loan}/report_return').status_code == 409
    post(client, '/logout')
    login(client)
    assert post(client, f'/loans/{loan}/collect').status_code == 409
    assert post(client, f'/loans/{loan}/accept').status_code == 302
    assert post(client, f'/loans/{loan}/accept').status_code == 409
    assert post(client, f'/loans/{loan}/collect').status_code == 302
    assert post(client, f'/loans/{loan}/collect').status_code == 409
    assert post(client, f'/loans/{loan}/cancel').status_code == 409
    assert post(client, f'/loans/{loan}/report_return').status_code == 403
    post(client, '/logout')
    login(client, 'bjorn')
    assert post(client, f'/loans/{loan}/collect').status_code == 403
    assert post(client, f'/loans/{loan}/return').status_code == 403
    assert post(client, f'/loans/{loan}/cancel').status_code == 409
    assert post(client, f'/loans/{loan}/report_return').status_code == 302
    assert post(client, f'/loans/{loan}/report_return').status_code == 409
    assert loan_state(app, loan) == 'COLLECTED'
    post(client, '/logout')
    login(client)
    assert post(client, f'/loans/{loan}/return').status_code == 302
    assert post(client, f'/loans/{loan}/return').status_code == 409
    assert loan_state(app, loan) == 'RETURNED'
    with app.app_context():
        assert [row[0] for row in get_db().execute('SELECT action FROM events WHERE loan_id=? ORDER BY id', (loan,))] == ['request','accept','collect','report_return','return']


def test_r08_rendered_action_forms_follow_journey(client, app):
    borrower = client
    owner = app.test_client()
    login(borrower, 'bjorn')
    login(owner, 'astrid')
    loan = request_loan(borrower, '2026-10-10', '2026-10-10')
    rendered_loan_forms(borrower, loan, ['cancel'])
    forms = rendered_loan_forms(owner, loan, ['accept','decline','cancel'])
    submit_rendered(owner, forms['accept'])
    rendered_loan_forms(borrower, loan, ['cancel'])
    forms = rendered_loan_forms(owner, loan, ['collect','cancel'])
    submit_rendered(owner, forms['collect'])
    rendered_loan_forms(owner, loan, ['return'])
    forms = rendered_loan_forms(borrower, loan, ['report_return'])
    submit_rendered(borrower, forms['report_return'])
    assert 'Lånet er fortsatt hentet til eieren bekrefter' in borrower.get(f'/loans/{loan}').text
    rendered_loan_forms(borrower, loan, [])
    forms = rendered_loan_forms(owner, loan, ['return'])
    submit_rendered(owner, forms['return'])
    for participant in [owner, borrower]:
        rendered_loan_forms(participant, loan, [])
        response = participant.get(f'/loans/{loan}')
        assert 'Lånet er avsluttet' in response.text
        assert 'Lånet er fortsatt hentet til eieren bekrefter' not in response.text


def test_r08_collection_period_and_missed_collection(client, clock):
    login(client, 'bjorn')
    loan = request_loan(client, '2026-10-12','2026-10-12')
    post(client, '/logout')
    login(client)
    post(client, f'/loans/{loan}/accept')
    assert post(client, f'/loans/{loan}/collect').status_code == 409
    clock['today'] = date(2026,10,13)
    response = client.get(f'/loans/{loan}')
    assert 'Hentefristen er passert' in response.text
    assert 'Registrer henting' not in response.text
    assert post(client, f'/loans/{loan}/collect').status_code == 409
    assert post(client, f'/loans/{loan}/cancel').status_code == 302


def test_r09_overdue_future_booking_and_return_release(client, app, clock):
    login(client, 'bjorn')
    first = request_loan(client, '2026-10-10','2026-10-10')
    future = request_loan(client, '2026-10-11','2026-10-12')
    pending = request_loan(client, '2026-10-13','2026-10-14')
    post(client, '/logout')
    login(client)
    post(client, f'/loans/{first}/accept')
    post(client, f'/loans/{future}/accept')
    post(client, f'/loans/{first}/collect')
    clock['today'] = date(2026,10,11)
    assert 'Forsinket' in client.get(f'/loans/{first}').text
    assert 'henting er blokkert' in client.get(f'/loans/{future}').text
    assert post(client, f'/loans/{pending}/accept').status_code == 409
    assert post(client, f'/loans/{future}/collect').status_code == 409
    assert loan_state(app, future) == 'ACCEPTED'
    assert post(client, f'/loans/{first}/return').status_code == 302
    assert post(client, f'/loans/{future}/collect').status_code == 302
    assert post(client, f'/loans/{pending}/accept').status_code == 302


def test_r09_list_explains_missed_and_blocked_handover(client, app, clock):
    login(client, 'bjorn')
    first = request_loan(client, '2026-10-10','2026-10-10')
    later = request_loan(client, '2026-10-11','2026-10-12')
    post(client, '/logout')
    login(client)
    assert post(client, f'/loans/{first}/accept').status_code == 302
    assert post(client, f'/loans/{later}/accept').status_code == 302
    assert post(client, f'/loans/{first}/collect').status_code == 302
    clock['today'] = date(2026,10,13)
    for username in ['astrid','bjorn']:
        post(client, '/logout')
        login(client, username)
        listing = client.get('/loans')
        assert listing.status_code == 200
        assert f'href="/loans/{later}"' in listing.text
        assert 'Hentefristen er passert. Lånet kan avlyses.' in listing.text
        assert 'Henting er blokkert til et forsinket lån er tilbakelevert.' in listing.text
        detail = client.get(f'/loans/{later}')
        assert 'Denne avtalen er fortsatt synlig' in detail.text
        assert 'framtidige avtalen' not in detail.text


@pytest.mark.parametrize('state,show_contact', [('REQUESTED',False),('ACCEPTED',True),('COLLECTED',True),('RETURNED',True),('DECLINED',False),('CANCELLED',False)])
def test_r10_html_and_api_privacy(client, app, state, show_contact):
    login(client, 'bjorn')
    loan = request_loan(client)
    with app.app_context():
        get_db().execute('UPDATE loans SET state=? WHERE id=?', (state,loan))
    for username in ['bjorn','astrid']:
        post(client, '/logout')
        login(client, username)
        html = client.get(f'/loans/{loan}')
        api = client.get(f'/api/loans/{loan}')
        assert html.status_code == api.status_code == 200
        assert ('astrid@example.invalid' in html.text) == show_contact
        assert ('contacts' in api.json) == show_contact
    assert 'example.invalid' not in client.get('/').text
    assert 'example.invalid' not in client.get('/items/1').text
    post(client, '/logout')
    login(client, 'celine')
    for path in [f'/loans/{loan}',f'/api/loans/{loan}',f'/loans/{loan+100}']:
        response = client.get(path)
        assert response.status_code == 404 and 'example.invalid' not in response.text
    assert post(client, f'/loans/{loan}/cancel').status_code == 404
    post(client, '/logout')
    assert client.get(f'/api/loans/{loan}').status_code == 401


def test_r10_loan_index_filters_and_groups_participants(client, app):
    with app.app_context():
        db = get_db()
        borrowed_item = db.execute('INSERT INTO items(owner_id,title,description,condition,area,image) VALUES(2,?,?,?,?,?)',
                                   ('Bjørns gjenstand','Fiktiv','Bra','Trolla','demo-drill.png')).lastrowid
        owned_loan = db.execute("INSERT INTO loans(item_id,borrower_id,start_date,end_date) VALUES(1,2,'2026-10-10','2026-10-12')").lastrowid
        borrowed_loan = db.execute("INSERT INTO loans(item_id,borrower_id,start_date,end_date) VALUES(?,1,'2026-10-10','2026-10-12')", (borrowed_item,)).lastrowid
    owned_heading = 'Mine gjenstander – andres forespørsler'
    borrowed_heading = 'Det jeg ønsker å låne'
    for username, owned, borrowed in [('astrid',owned_loan,borrowed_loan), ('bjorn',borrowed_loan,owned_loan)]:
        login(client, username)
        response = client.get('/loans')
        assert response.status_code == 200
        groups = RenderedPage(response.text).groups
        assert groups[owned_heading] == [f'/loans/{owned}']
        assert groups[borrowed_heading] == [f'/loans/{borrowed}']
        post(client, '/logout')
    login(client, 'celine')
    response = client.get('/loans')
    groups = RenderedPage(response.text).groups
    assert groups[owned_heading] == groups[borrowed_heading] == []
    assert f'href="/loans/{owned_loan}"' not in response.text
    assert f'href="/loans/{borrowed_loan}"' not in response.text


@pytest.mark.parametrize('filename,content', [('pretend.png',b'not an image'),('picture.svg',b'<svg></svg>'),('../attack.png',b'invalid'),('attack.exe',b'invalid'),('huge.png',b'x'*(5*1024*1024+1))], ids=['disguised','svg','path','executable','oversized'])
def test_r11_invalid_upload_no_partial_listing(client, app, filename, content):
    login(client)
    response = post(client, '/items/new', {'title':'Test','description':'Fiktiv','condition':'Bra','area':'Trolla', 'image':(io.BytesIO(content),filename)})
    assert response.status_code == 400
    assert count(app, 'items') == 1
    assert len(list(Path(app.config['UPLOAD_FOLDER']).iterdir())) == 1


@pytest.mark.parametrize('format,filename', [('PNG','valid.png'),('JPEG','valid.jpg')])
def test_r11_valid_images_generated_filename_metadata_removed(client, app, format, filename):
    login(client)
    stream = io.BytesIO()
    if format == 'PNG':
        info = PngImagePlugin.PngInfo()
        info.add_text('Secret', 'private metadata')
        Image.new('RGB',(20,20),'red').save(stream, format, pnginfo=info)
    else:
        exif = Image.Exif()
        exif[270] = 'private metadata'
        Image.new('RGB',(20,20),'red').save(stream, format, exif=exif)
    stream.seek(0)
    response = post(client, '/items/new', {'title':'Test','description':'Fiktiv','condition':'Bra','area':'Trolla','owner_id':3,'image':(stream,filename)})
    assert response.status_code == 302
    with app.app_context():
        item = get_db().execute('SELECT * FROM items WHERE id=2').fetchone()
        assert item['owner_id'] == 1 and item['image'] != filename
        with Image.open(Path(app.config['UPLOAD_FOLDER']) / item['image']) as picture:
            assert picture.format == 'PNG' and not picture.info and not picture.getexif()
    assert client.get('/images/session-secret').status_code == 404


def test_r11_exif_orientation_applied_before_metadata_removal(client, app):
    login(client)
    stream = io.BytesIO()
    exif = Image.Exif()
    exif[274] = 6  # Rotate a landscape phone photo 90 degrees clockwise for display.
    picture = Image.new('RGB',(30,10),'red')
    for x in range(15,30):
        for y in range(10):
            picture.putpixel((x,y),(0,0,255))
    picture.save(stream, 'JPEG', exif=exif, quality=100, subsampling=0)
    stream.seek(0)
    response = post(client, '/items/1/edit', {'title':'Drill','description':'Fiktiv','condition':'Bra','area':'Trolla','image':(stream,'phone.jpg')})
    assert response.status_code == 302
    image_url = RenderedPage(client.get('/items/1').text).images[0]
    served = client.get(image_url)
    assert served.status_code == 200
    with Image.open(io.BytesIO(served.data)) as oriented:
        assert oriented.size == (10,30)
        assert oriented.getpixel((5,5))[0] > 240
        assert oriented.getpixel((5,25))[2] > 240
        assert not oriented.info and not oriented.getexif()


def test_r11_current_listing_images_are_served(client, app):
    def fetch_image(item_id, size):
        page = client.get(f'/items/{item_id}')
        assert page.status_code == 200
        url = RenderedPage(page.text).images[0]
        response = client.get(url)
        assert response.status_code == 200 and response.mimetype == 'image/png'
        with Image.open(io.BytesIO(response.data)) as image:
            image.load()
            assert image.format == 'PNG' and image.size == size
        return url

    fetch_image(1, (800,520))
    login(client)
    response = post(client, '/items/new', {'title':'Ny','description':'Fiktiv','condition':'Bra','area':'Trolla','image':(png(),'new.png')})
    assert response.status_code == 302
    new_id = int(response.headers['Location'].rsplit('/',1)[1])
    old_url = fetch_image(new_id, (12,12))
    replacement = io.BytesIO()
    Image.new('RGB',(20,8),'blue').save(replacement,'PNG')
    replacement.seek(0)
    response = post(client, f'/items/{new_id}/edit', {'title':'Ny','description':'Fiktiv','condition':'Bra','area':'Trolla','image':(replacement,'replacement.png')})
    assert response.status_code == 302
    assert fetch_image(new_id, (20,8)) != old_url
    assert client.get(old_url).status_code == 404


@pytest.mark.parametrize('failure', ['pixel-limit','bomb-warning','bomb-error','image-save'])
def test_r11_decoder_limits_and_failed_save_leave_no_partial_upload(client, app, monkeypatch, failure):
    from trolladel import catalogue
    login(client)
    before_files = set(Path(app.config['UPLOAD_FOLDER']).iterdir())
    with app.app_context():
        before_item = dict(get_db().execute('SELECT * FROM items WHERE id=1').fetchone())
    upload = png()
    if failure == 'pixel-limit':
        class Oversized:
            format = 'PNG'
            width, height = 5000,4001

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def load(self):
                pytest.fail('Pixel limit must be checked before decoding.')

        monkeypatch.setattr(catalogue.Image, 'open', lambda *args: Oversized())
    elif failure in ('bomb-warning','bomb-error'):
        # Exercise Pillow's real warning/error thresholds on a small valid image.
        monkeypatch.setattr(catalogue.Image, 'MAX_IMAGE_PIXELS', 100 if failure == 'bomb-warning' else 50)
    else:
        def partial_save(self, destination, *args, **kwargs):
            Path(destination).touch()
            raise OSError('simulated interrupted image write')

        monkeypatch.setattr(Image.Image, 'save', partial_save)
    response = post(client, '/items/1/edit', {'title':'Must not save','description':'Fiktiv','condition':'Bra','area':'Trolla','image':(upload,'valid.png')})
    assert response.status_code == 400
    with app.app_context():
        assert dict(get_db().execute('SELECT * FROM items WHERE id=1').fetchone()) == before_item
        assert get_db().execute('SELECT COUNT(*) FROM items').fetchone()[0] == 1
    assert set(Path(app.config['UPLOAD_FOLDER']).iterdir()) == before_files


def test_r11_failed_database_write_cleans_upload(client, app):
    login(client)
    with app.app_context():
        get_db().execute("CREATE TRIGGER prevent_insert BEFORE INSERT ON items BEGIN SELECT RAISE(ABORT,'test failure'); END")
    with pytest.raises(Exception, match='test failure'):
        post(client, '/items/new', {'title':'Test','description':'Fiktiv','condition':'Bra','area':'Trolla','image':(png(),'valid.png')})
    assert count(app, 'items') == 1
    assert len(list(Path(app.config['UPLOAD_FOLDER']).iterdir())) == 1


def test_initialization_preserves_existing_data(app):
    with app.app_context():
        get_db().execute("UPDATE items SET title='Bevar meg' WHERE id=1")
        init_db()
        assert get_db().execute('SELECT title FROM items WHERE id=1').fetchone()[0] == 'Bevar meg'
        assert get_db().execute('SELECT COUNT(*) FROM users').fetchone()[0] == 3


def test_empty_catalogue(client, app):
    with app.app_context():
        get_db().execute('DELETE FROM items')
    assert 'Ingen gjenstander ennå' in client.get('/').text


@pytest.mark.parametrize('utc_hour,utc_minute,expected_day', [(21,59,9),(22,0,10),(22,30,10)])
def test_timezone_available_and_oslo_midnight(app, monkeypatch, utc_hour, utc_minute, expected_day):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    import trolladel
    instant = datetime(2026,10,9,utc_hour,utc_minute,tzinfo=ZoneInfo('UTC'))

    class ControlledDatetime:
        @staticmethod
        def now(timezone):
            assert timezone.key == 'Europe/Oslo'
            return instant.astimezone(timezone)

    monkeypatch.setattr(trolladel, 'datetime', ControlledDatetime)
    app.config.pop('TODAY')
    with app.app_context():
        assert trolladel.today() == date(2026,10,expected_day)
        if expected_day == 10:
            assert trolladel.today() != instant.date()
