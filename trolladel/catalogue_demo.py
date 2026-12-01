"""Add the second batch of catalogue examples without resetting demo data."""
from pathlib import Path

from flask import current_app

from .db import get_db
from .demo_data import AREAS, BATCH, ITEMS, demo_image

CATALOGUE_BATCH = 'catalogue-categories-and-12-items-v1'
DEMO_CATEGORIES = {
    'music': ('Akustisk gitar', 'Elektrisk gitar', 'Bassgitar', 'Digitalpiano',
              'Forsterker til gitar', 'PA-høyttalere', 'Mikrofon med stativ'),
    'events': ('Partytelt 3 x 6 meter', 'Projektor med lerret', 'Popcornmaskin',
               'Sammenleggbare bord', 'Stoler til selskap'),
    'home': ('Kamera med objektiv', 'Kamerastativ', 'Symaskin', 'Vaffeljern',
             'Kjøkkenmaskin', 'Iskremmaskin', 'Brettspillpakke'),
}

# Title, category, fictional daily price in NOK, area index, included equipment.
EXTRA_ITEMS = (
    ('Skredsøkersett til øving', 'outdoors', 80, 0, 'Øvingssender, søkestang og spade.'),
    ('Karaokesett', 'music', 90, 0, 'To mikrofoner og en liten høyttaler.'),
    ('Lyskastersett til selskap', 'events', 100, 1, 'To LED-lamper og stativer.'),
    ('Strikkemaskin', 'home', 65, 0, 'Manuell maskin med tilbehør.'),
    ('Arbeidslampe med stativ', 'tools', 45, 0, 'LED-lampe med justerbar høyde.'),
    ('Liten møbel- og flekkrenser', 'cleaning', 75, 2, 'Håndmunnstykke til små flater.'),
    ('Hagevalse', 'garden', 35, 0, 'Håndvalse til plenarbeid.'),
    ('Bagasjevogn til sykkel', 'transport', 60, 1, 'Lett vogn til varer og utstyr.'),
    ('Fiolin for nybegynnere', 'music', 0, 2, 'Bue, etui og harpiks.'),
    ('Termokanner til dugnad', 'events', 0, 0, 'To store kanner til varm drikke.'),
    ('Puslespillbrett med skuffer', 'home', 0, 1, 'Oppbevaringsbrett til 1 000 brikker.'),
    ('Akebrett med håndtak', 'outdoors', 0, 0, 'To akebrett med trekkesnor.'),
)


def add_catalogue_examples():
    db = get_db()
    uploads = Path(current_app.config['UPLOAD_FOLDER'])
    created = []

    def write_card(filename, title, category, index):
        path = uploads / filename
        content = demo_image(title, category, index)
        # A prior process may have stopped after writing a card but before commit.
        if path.exists() and path.read_bytes() == content:
            return
        with path.open('xb') as stream:
            created.append(path)
            stream.write(content)

    db.execute('BEGIN IMMEDIATE')
    try:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='demo_batches'").fetchone():
            raise ValueError('Importer grunnpakken med fiktive data først.')
        batches = {row['batch'] for row in db.execute(
            'SELECT batch FROM demo_batches WHERE batch IN (?, ?)', (BATCH, CATALOGUE_BATCH))}
        if CATALOGUE_BATCH in batches:
            db.commit()
            return 0, 0
        if BATCH not in batches:
            raise ValueError('Importer grunnpakken med fiktive data først.')

        category_by_title = {title: category for category, titles in DEMO_CATEGORIES.items()
                             for title in titles}
        recategorized = 0
        for index, (title, old_category, _, _) in enumerate(ITEMS):
            if old_category != 'other' or title not in category_by_title:
                continue
            number = index + 1
            row = db.execute(
                """SELECT i.id FROM items i JOIN users u ON i.owner_id=u.id
                   WHERE i.title=? AND i.category='other' AND i.image IN (?, ?)
                   AND u.username=? AND i.description LIKE 'FIKTIV DEMOOPPFØRING. %'""",
                (title, f'trolladel-fictional-v1-{number:02d}.png',
                 f'trolladel-fictional-v2-{number:02d}.png', f'demo{index % 30 + 1:02d}')).fetchone()
            if row is None:
                continue
            category = category_by_title[title]
            filename = f'trolladel-fictional-category-{number:02d}.png'
            write_card(filename, title, category, index)
            db.execute('UPDATE items SET category=?,image=? WHERE id=?', (category, filename, row['id']))
            recategorized += 1

        owners = {row['username']: row['id'] for row in db.execute(
            "SELECT id,username FROM users WHERE contact LIKE 'demo%@example.invalid'")}
        for number, (title, category, price, area_index, detail) in enumerate(EXTRA_ITEMS, 1):
            owner = owners[f'demo{number:02d}']
            area, latitude, longitude = AREAS[area_index]
            filename = f'trolladel-fictional-extra-{number:02d}.png'
            write_card(filename, title, category, number)
            description = f'FIKTIV DEMOOPPFØRING. {detail} Eksempel på lån eller leie, uten reell tilgjengelighet.'
            db.execute(
                """INSERT INTO items(owner_id,title,description,condition,area,image,
                                     daily_price_ore,category,latitude_tenths,longitude_tenths)
                   VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (owner, title, description, 'God stand (fiktiv demo)',
                 f'{area} (fiktivt demoområde)', filename, price * 100, category, latitude, longitude))

        db.execute('INSERT INTO demo_batches(batch,users_added,items_added) VALUES(?,0,?)',
                   (CATALOGUE_BATCH, len(EXTRA_ITEMS)))
        db.commit()
        return len(EXTRA_ITEMS), recategorized
    except Exception:
        db.rollback()
        for path in created:
            path.unlink(missing_ok=True)
        raise
