import io
import uuid
import warnings
from pathlib import Path
from urllib.parse import urlsplit

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, send_from_directory, session, url_for
from PIL import Image, ImageOps, UnidentifiedImageError

from .auth import login_required
from .db import get_db
from .pricing import daily_price, quote
from .discovery import CATEGORIES, location, map_groups, favorite_ids, unavailable_items

bp = Blueprint('catalogue', __name__)
FIELDS = ('title', 'description', 'condition', 'area')
MAX_IMAGES = 6


def item_images(item):
    """Legacy cover stays authoritative; additional pictures migrate additively."""
    return [item['image']] + [row['filename'] for row in get_db().execute(
        'SELECT filename FROM item_images WHERE item_id=? AND filename<>? ORDER BY position',
        (item['id'], item['image']))]


def get_item(item_id):
    item = get_db().execute('SELECT i.*,u.name AS owner_name FROM items i JOIN users u ON u.id=i.owner_id WHERE i.id=?', (item_id,)).fetchone()
    if item is None:
        abort(404, 'Gjenstanden finnes ikke.')
    return item


def save_image(upload):
    name = upload.filename or ''
    if '/' in name or '\\' in name or Path(name).suffix.lower() not in ('.jpg', '.jpeg', '.png'):
        raise ValueError('Velg et bilde med et vanlig filnavn og filtypen JPEG eller PNG.')
    raw = upload.stream.read(5 * 1024 * 1024 + 1)
    if len(raw) > 5 * 1024 * 1024:
        raise ValueError('Bildet må være høyst 5 MiB.')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as source:
                if source.format not in ('JPEG', 'PNG'):
                    raise ValueError('Bildets innhold må være JPEG eller PNG.')
                if source.width * source.height > 20_000_000:
                    raise ValueError('Bildet har for mange piksler. Velg et mindre bilde.')
                source.load()
                oriented = ImageOps.exif_transpose(source)
                # Rebuild pixels to discard EXIF, text chunks and all uploaded metadata.
                clean = Image.new('RGB', oriented.size)
                clean.paste(oriented.convert('RGB'))
                clean.thumbnail((1600, 1600))
                filename = f'{uuid.uuid4().hex}.png'
                destination = Path(current_app.config['UPLOAD_FOLDER']) / filename
                try:
                    clean.save(destination, 'PNG')
                except Exception:
                    destination.unlink(missing_ok=True)
                    raise
                return filename
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise ValueError('Filen kan ikke leses som et trygt JPEG- eller PNG-bilde.') from error


@bp.get('/')
def index():
    from . import today
    from .loans import validate_dates
    db = get_db()
    items = db.execute('SELECT i.*,u.name AS owner_name FROM items i JOIN users u ON u.id=i.owner_id ORDER BY i.id DESC').fetchall()
    catalogue_empty = not items
    filters = {field: request.args.get(field, '').strip() for field in
               ('q', 'area', 'category', 'mode', 'max_price', 'sort', 'start_date', 'end_date', 'favorites')}
    error = None
    days = None
    try:
        if len(filters['q']) > 120 or len(filters['area']) > 120:
            raise ValueError('Søket kan ha høyst 120 tegn.')
        if filters['category'] and filters['category'] not in CATEGORIES:
            raise ValueError('Velg en av kategoriene.')
        if filters['mode'] not in ('', 'free', 'rental') or filters['sort'] not in ('', 'newest', 'price', 'price_desc'):
            raise ValueError('Velg gyldig prisfilter og sortering.')
        if filters['favorites'] not in ('', '1'):
            raise ValueError('Velg gyldig favorittfilter.')
        saved = favorite_ids(db, g.user['id'] if g.get('user') else None)
        if filters['favorites'] and not g.get('user'):
            abort(401, 'Logg inn for å se dine favoritter.')
        unavailable = set()
        if filters['start_date'] or filters['end_date']:
            validate_dates(filters['start_date'], filters['end_date'], today())
            days = quote(filters['start_date'], filters['end_date'], 0)['days']
            unavailable = unavailable_items(db, filters['start_date'], filters['end_date'], today())
        maximum = None
        if filters['max_price']:
            maximum = 0 if filters['max_price'] in ('0', '0,00', '0.00') else daily_price('rental', filters['max_price'])
        items = [item for item in items
                 if (not filters['q'] or filters['q'].casefold() in (item['title'] + ' ' + item['description']).casefold())
                 and (not filters['area'] or filters['area'].casefold() in item['area'].casefold())
                 and (not filters['category'] or item['category'] == filters['category'])
                 and (not filters['mode'] or (item['daily_price_ore'] == 0) == (filters['mode'] == 'free'))
                 and (not filters['favorites'] or item['id'] in saved)
                 and item['id'] not in unavailable
                 and (maximum is None or item['daily_price_ore'] <= maximum)]
        if filters['sort'] in ('price', 'price_desc'):
            items = sorted(items, key=lambda item: item['daily_price_ore'], reverse=filters['sort'] == 'price_desc')
    except ValueError as problem:
        error, items = str(problem), []
    # Each chip removes just its own filter, preserving all other search values.
    labels = {'q': 'Søk', 'area': 'Område', 'category': 'Kategori', 'mode': 'Prisvalg',
              'max_price': 'Maks kr/dag', 'favorites': 'Favoritter'}
    active_filters = []
    for field, label in labels.items():
        if not filters[field]:
            continue
        display = (CATEGORIES.get(filters[field], filters[field]) if field == 'category'
                   else {'free': 'Gratis', 'rental': 'Leie'}.get(filters[field], filters[field]) if field == 'mode'
                   else 'Mine lagrede' if field == 'favorites' else filters[field])
        kept = {key: value for key, value in filters.items() if value and key != field}
        active_filters.append({'label': f'{label}: {display}', 'url': url_for('catalogue.index', **kept)})
    if filters['start_date'] or filters['end_date']:
        kept = {key: value for key, value in filters.items() if value and key not in ('start_date', 'end_date')}
        active_filters.append({'label': f"Datoer: {filters['start_date']} – {filters['end_date']}",
                               'url': url_for('catalogue.index', **kept)})
    category_filters = {field: value for field, value in filters.items() if value and field != 'category'}
    category_links = [{'key': '', 'label': 'Alle kategorier',
                       'url': url_for('catalogue.index', **category_filters)}]
    category_links.extend({'key': key, 'label': label,
                           'url': url_for('catalogue.index', category=key, **category_filters)}
                          for key, label in CATEGORIES.items())
    detail_dates = {key: filters[key] for key in ('start_date', 'end_date')} if days else {}
    return render_template('catalogue.html', items=items, filters=filters, error=error,
                           days=days, detail_dates=detail_dates, active_filters=active_filters,
                           catalogue_empty=catalogue_empty,
                           category_links=category_links, favorite_return=request.full_path.rstrip('?'),
                           map_groups=map_groups(items)), 400 if error else 200


@bp.get('/items/<int:item_id>')
def detail(item_id):
    from . import today
    from .loans import validate_dates
    item = get_item(item_id)
    saved = session.get('saved_item_draft')
    draft_key = None
    if saved and saved['item_id'] == item_id and g.get('user') and saved['user_id'] == g.user['id']:
        draft_key = session.pop('saved_item_draft')['key']
    values = {key: request.args.get(key, '').strip() for key in ('start_date', 'end_date')}
    availability = None
    search_quote = None
    error = None
    if any(values.values()):
        try:
            validate_dates(values['start_date'], values['end_date'], today())
            availability = item_id not in unavailable_items(get_db(), values['start_date'], values['end_date'], today())
            search_quote = quote(values['start_date'], values['end_date'], item['daily_price_ore'])
        except ValueError as problem:
            error = str(problem)
    return render_template('item.html', item=item, error=error, values=values,
                           availability=availability, search_quote=search_quote,
                           saved_draft_key=draft_key), 400 if error else 200


@bp.post('/items/<int:item_id>/favorite')
@login_required
def save_favorite(item_id):
    get_item(item_id)
    saved = request.form.get('saved')
    destination = request.form.get('next', url_for('catalogue.detail', item_id=item_id))
    try:
        parsed = urlsplit(destination)
    except ValueError:
        abort(400, 'Ugyldig returadresse.')
    if (saved not in ('0', '1') or parsed.scheme or parsed.netloc or parsed.fragment
            or parsed.path not in ('/', url_for('catalogue.detail', item_id=item_id))
            or '\\' in destination or any(ord(char) < 32 for char in destination)):
        abort(400, 'Ugyldig favorittvalg eller returadresse.')
    db = get_db()
    if saved == '1':
        db.execute('INSERT OR IGNORE INTO favorites(user_id,item_id) VALUES(?,?)', (g.user['id'], item_id))
        flash('Gjenstanden er lagret i dine favoritter.')
    else:
        db.execute('DELETE FROM favorites WHERE user_id=? AND item_id=?', (g.user['id'], item_id))
        flash('Gjenstanden er fjernet fra dine favoritter.')
    return redirect(destination)


@bp.route('/items/new', methods=['GET', 'POST'])
@bp.route('/items/<int:item_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(item_id=None):
    item = get_item(item_id) if item_id is not None else None
    if item is not None and item['owner_id'] != g.user['id']:
        abort(403, 'Bare eieren kan endre gjenstanden.')
    values = dict(item) if item else {}
    rate = values.get('daily_price_ore', 0)
    values.update(sharing_mode='rental' if rate else 'free', daily_price=f'{rate // 100},{rate % 100:02d}' if rate else '')
    for key, stored in [('latitude', 'latitude_tenths'), ('longitude', 'longitude_tenths')]:
        values[key] = str(values[stored] / 10) if values.get(stored) is not None else ''
    error = None
    filenames = []
    if request.method == 'POST':
        values = {field: request.form.get(field, '').strip() for field in FIELDS}
        values.update(sharing_mode=request.form.get('sharing_mode', 'rental' if rate else 'free'),
                      daily_price=request.form.get('daily_price', '').strip())
        values.update(category=request.form.get('category', item['category'] if item else 'other'),
                      latitude=request.form.get('latitude', str(item['latitude_tenths'] / 10) if item and item['latitude_tenths'] is not None else ''),
                      longitude=request.form.get('longitude', str(item['longitude_tenths'] / 10) if item and item['longitude_tenths'] is not None else ''))
        values['replace_images'] = request.form.get('replace_images') == '1'
        try:
            if any(not values[field] for field in FIELDS):
                raise ValueError('Fyll ut tittel, beskrivelse, tilstand og omtrentlig område.')
            if any(len(values[field]) > limit for field, limit in [('title', 120), ('description', 3000), ('condition', 200), ('area', 120)]):
                raise ValueError('Teksten er for lang. Tittel og område kan ha 120 tegn, tilstand 200 og beskrivelse 3000.')
            price = daily_price(values['sharing_mode'], values['daily_price'])
            if values['category'] not in CATEGORIES:
                raise ValueError('Velg en av kategoriene.')
            latitude, longitude = location(values['latitude'], values['longitude'])
            uploads = [upload for upload in request.files.getlist('images') if upload.filename]
            legacy_upload = request.files.get('image')
            if legacy_upload and legacy_upload.filename:
                uploads.append(legacy_upload)
            replace = values['replace_images'] or bool(legacy_upload and legacy_upload.filename)
            if len(uploads) > MAX_IMAGES:
                raise ValueError('Du kan ha høyst seks bilder per gjenstand. Velg færre bilder.')
            if not uploads and (item is None or replace):
                raise ValueError('Velg minst ett JPEG- eller PNG-bilde.')
            for upload in uploads:
                try:
                    filenames.append(save_image(upload))
                except ValueError as problem:
                    raise ValueError(f'{upload.filename}: {problem} Teksten er beholdt. Velg bildene på nytt.') from problem
            db = get_db()
            db.execute('BEGIN IMMEDIATE')
            if item:
                # Re-read inside the lock: simultaneous edits cannot exceed the limit
                # or discard pictures appended after the initial form read.
                current = db.execute('SELECT * FROM items WHERE id=?', (item_id,)).fetchone()
                if current is None:
                    abort(404, 'Gjenstanden finnes ikke.')
                pictures = ([] if replace else item_images(current)) + filenames
                if len(pictures) > MAX_IMAGES:
                    raise ValueError('Du kan ha høyst seks bilder totalt. Velg færre eller erstatt de eksisterende bildene.')
                result = db.execute('UPDATE items SET title=?,description=?,condition=?,area=?,image=COALESCE(?,image),daily_price_ore=?,category=?,latitude_tenths=?,longitude_tenths=? WHERE id=? AND owner_id=?',
                                    (*[values[field] for field in FIELDS], pictures[0] if filenames else None, price, values['category'], latitude, longitude, item_id, g.user['id']))
                if result.rowcount != 1:
                    abort(403, 'Bare eieren kan endre gjenstanden.')
            else:
                result = db.execute('INSERT INTO items(title,description,condition,area,image,owner_id,daily_price_ore,category,latitude_tenths,longitude_tenths) VALUES(?,?,?,?,?,?,?,?,?,?)',
                                    (*[values[field] for field in FIELDS], filenames[0], g.user['id'], price, values['category'], latitude, longitude))
                item_id = result.lastrowid
                pictures = filenames
            if filenames:
                db.execute('DELETE FROM item_images WHERE item_id=?', (item_id,))
                db.executemany('INSERT INTO item_images(item_id,filename,position) VALUES(?,?,?)',
                               [(item_id, name, number) for number, name in enumerate(pictures[1:], 1)])
            db.commit()
        except Exception as problem:
            get_db().rollback()
            for filename in filenames:
                (Path(current_app.config['UPLOAD_FOLDER']) / filename).unlink(missing_ok=True)
            if not isinstance(problem, ValueError):
                raise
            error = str(problem)
        else:
            flash('Gjenstanden er lagret.')
            session['saved_item_draft'] = {'item_id': item_id, 'user_id': g.user['id'], 'key': f"{g.user['id']}:{request.path}"}
            return redirect(url_for('catalogue.detail', item_id=item_id))
    return render_template('item_form.html', item=item, values=values, error=error), 400 if error else 200


@bp.get('/images/<filename>')
def image(filename):
    # Only current catalogue images are public; never expose arbitrary instance files.
    if not get_db().execute('SELECT 1 FROM items WHERE image=? UNION ALL SELECT 1 FROM item_images WHERE filename=?', (filename, filename)).fetchone():
        abort(404)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
