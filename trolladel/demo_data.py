"""Explicit, additive demo expansion. Run with python -m trolladel.demo_data.

Never runs at application startup. Batch marker prevents duplicate imports.
All names, contacts, prices and map positions below are fictional test data.
"""
import io
from pathlib import Path

from flask import current_app
from PIL import Image, ImageDraw, ImageFont
from werkzeug.security import generate_password_hash

from .db import get_db
from .discovery import CATEGORIES

BATCH = 'fictional-30-people-80-items-v1'
NAMES = (
    'Ada', 'Emil', 'Amina', 'Tobias', 'Sofia', 'Noah', 'Maja', 'Oskar',
    'Iben', 'Jonas', 'Lea', 'Henrik', 'Nora', 'Isak', 'Sara', 'Oliver',
    'Ingrid', 'Filip', 'Selma', 'Elias', 'Liv', 'Jakob', 'Yasmin', 'William',
    'Tuva', 'Lukas', 'Hedda', 'Sander', 'Frida', 'Leon',
)
# Synthetic coarse area indicators; not homes or verified pickup locations.
AREAS = (
    ('Trolla', 634, 103), ('Trondheim', 634, 104), ('Molde', 628, 72),
    ('Oslo', 599, 108), ('Bergen', 604, 53), ('Stavanger', 590, 57),
    ('Tromsø', 697, 189), ('Bodø', 673, 144), ('Kristiansand', 582, 80),
    ('Ålesund', 625, 62), ('Lillehammer', 611, 104), ('Alta', 700, 233),
)
# Title, existing category, fictional daily NOK price (0 = free), included kit.
ITEMS = (
    ('Akustisk gitar', 'other', 0, 'Gigbag og plekter følger med.'),
    ('Elbil til helgetur', 'transport', 650, 'Fiktiv femseter; kun en demo av bilutleie.'),
    ('Batteridrill med bits', 'tools', 50, 'To batterier, lader og bitssett følger med.'),
    ('Tepperenser', 'cleaning', 150, 'Munnstykke til tepper og polstrede møbler følger med.'),
    ('Kajakk med padleåre', 'outdoors', 180, 'Padleåre og flytevest følger med.'),
    ('Partytelt 3 x 6 meter', 'other', 250, 'Vegger, plugger og transportbag følger med.'),
    ('Terrengsykkel', 'transport', 120, 'Hjelm og sykkellås følger med.'),
    ('Plenklipper', 'garden', 100, 'Oppsamler og lader følger med.'),
    ('Projektor med lerret', 'other', 200, 'Lerret, HDMI-kabel og fjernkontroll følger med.'),
    ('Telt til fire personer', 'outdoors', 90, 'Stenger, plugger og bunnduk følger med.'),
    ('Elektrisk gitar', 'other', 80, 'Kabel, reim og etui følger med.'),
    ('Bassgitar', 'other', 90, 'Etui og instrumentkabel følger med.'),
    ('Digitalpiano', 'other', 130, 'Stativ og pedal følger med.'),
    ('Forsterker til gitar', 'other', 60, 'Strømkabel og instrumentkabel følger med.'),
    ('PA-høyttalere', 'other', 220, 'To stativer og kabler følger med.'),
    ('Mikrofon med stativ', 'other', 45, 'Mikrofonkabel og stativ følger med.'),
    ('Kamera med objektiv', 'other', 160, 'Kameraveske, minnekort og lader følger med.'),
    ('Kamerastativ', 'other', 0, 'Transportveske og hurtigplate følger med.'),
    ('Symaskin', 'other', 70, 'Pedal og grunnleggende tilbehør følger med.'),
    ('Vaffeljern', 'other', 0, 'Dobbelt vaffeljern til et lite arrangement.'),
    ('Kjøkkenmaskin', 'other', 80, 'Bolle, visp og eltekrok følger med.'),
    ('Iskremmaskin', 'other', 75, 'Frysebolle og blandespade følger med.'),
    ('Popcornmaskin', 'other', 140, 'Måleskje og serveringsskuff følger med.'),
    ('Sammenleggbare bord', 'other', 65, 'To bord til selskap eller dugnad.'),
    ('Stoler til selskap', 'other', 50, 'Seks sammenleggbare stoler.'),
    ('Brettspillpakke', 'other', 0, 'Tre spill til en hyggelig spillkveld.'),
    ('Koffert til langtur', 'other', 0, 'Romslig koffert med hjul.'),
    ('Sirkelsag', 'tools', 90, 'Sagblad, føring og oppbevaringskasse følger med.'),
    ('Stikksag', 'tools', 55, 'Blader til tre og plast følger med.'),
    ('Kapp- og gjærsag', 'tools', 130, 'Sagblad og anlegg følger med.'),
    ('Bordsag', 'tools', 180, 'Anlegg og skyvepinne følger med.'),
    ('Multiverktøy', 'tools', 60, 'Slipeplate og et utvalg blader følger med.'),
    ('Borskrutrekker', 'tools', 45, 'Batteri, lader og bits følger med.'),
    ('Slagdrill', 'tools', 85, 'Bor og håndtak følger med.'),
    ('Bajonettsag', 'tools', 80, 'To sagblader og lader følger med.'),
    ('Eksentersliper', 'tools', 55, 'Støvpose og slipeplate følger med.'),
    ('Vinkelsliper', 'tools', 65, 'Sidehåndtak og transportkasse følger med.'),
    ('Laseravstandsmåler', 'tools', 0, 'Etui og batterier følger med.'),
    ('Krysslaser', 'tools', 75, 'Lite stativ og transportbag følger med.'),
    ('Stige', 'tools', 0, 'Sammenleggbar stige til små prosjekter.'),
    ('Verktøykasse', 'tools', 0, 'Hammer, tang, skrujern og målebånd.'),
    ('Fliskutter', 'tools', 100, 'Anlegg og oppbevaringskasse følger med.'),
    ('Høytrykkspyler', 'cleaning', 120, 'Slange og terrassemunnstykke følger med.'),
    ('Damprenser', 'cleaning', 80, 'Munnstykker til ulike flater følger med.'),
    ('Vindusvasker', 'cleaning', 35, 'Nal, flaske og lader følger med.'),
    ('Grovstøvsuger', 'cleaning', 70, 'Slange og gulvmunnstykke følger med.'),
    ('Møbelrenser', 'cleaning', 110, 'Håndmunnstykke og slange følger med.'),
    ('Gulvvaskemaskin', 'cleaning', 150, 'Rene børster og vanntank følger med.'),
    ('Avfukter', 'cleaning', 90, 'Vanntank og slange følger med.'),
    ('Feiemaskin', 'cleaning', 80, 'Manuell feiemaskin til uteområdet.'),
    ('Hekksaks', 'garden', 75, 'Batteri, lader og beskyttelse følger med.'),
    ('Løvblåser', 'garden', 65, 'Batteri og lader følger med.'),
    ('Trillebår', 'garden', 0, 'Romslig trillebår til en liten dugnad.'),
    ('Hageredskapspakke', 'garden', 0, 'Spade, rake og liten plantespade.'),
    ('Kompostkvern', 'garden', 150, 'Oppsamler og matepinne følger med.'),
    ('Jordfreser', 'garden', 200, 'Fiktiv maskin til et lite hageprosjekt.'),
    ('Beskjæringssaks', 'garden', 0, 'Håndsaks og lite etui følger med.'),
    ('Gressklipperobot', 'garden', 160, 'Ladestasjon og avgrensningsutstyr følger med.'),
    ('Vanningsutstyr', 'garden', 0, 'Slange, koblinger og spreder.'),
    ('SUP-brett', 'outdoors', 130, 'Pumpe, åre og bag følger med.'),
    ('Kano', 'outdoors', 190, 'To årer og to flytevester følger med.'),
    ('Tursekk 65 liter', 'outdoors', 0, 'Regntrekk følger med.'),
    ('Sovepose', 'outdoors', 35, 'Oppbevaringspose følger med.'),
    ('Liggeunderlag', 'outdoors', 0, 'Pakkpose følger med.'),
    ('Stormkjøkken', 'outdoors', 30, 'Gryter og vindskjerm følger med.'),
    ('Fiskestang', 'outdoors', 45, 'Snelle og transportpose følger med.'),
    ('Langrennsski', 'outdoors', 60, 'Staver følger med; størrelse avtales i demoen.'),
    ('Snowboard', 'outdoors', 100, 'Bindinger og transportbag følger med.'),
    ('Truger', 'outdoors', 50, 'Bæreveske følger med.'),
    ('Kikkert', 'outdoors', 0, 'Reim og etui følger med.'),
    ('Hengekøye', 'outdoors', 0, 'Oppheng og pakkpose følger med.'),
    ('Turgrill', 'outdoors', 45, 'Bærebag og rist følger med.'),
    ('Stasjonsvogn', 'transport', 550, 'Fiktiv bil med god bagasjeplass; ingen ekte avtale.'),
    ('Varebil', 'transport', 850, 'Fiktiv varebil til en flyttedag.'),
    ('Tilhenger', 'transport', 180, 'Fiktiv henger; stropper følger med.'),
    ('Lastesykkel', 'transport', 190, 'Lader, lås og hjelm følger med.'),
    ('Elsykkel', 'transport', 150, 'Lader, hjelm og lås følger med.'),
    ('Takboks', 'transport', 90, 'Fester og nøkkel følger med.'),
    ('Sykkelstativ til bil', 'transport', 75, 'Fester og stropper følger med.'),
    ('Flyttetralle', 'transport', 0, 'Sammenleggbar tralle til små flyttelass.'),
)


def demo_font(size):
    # Bundled font (license alongside it), no OS font or external font requests.
    return ImageFont.truetype(str(Path(__file__).with_name('static') / 'fonts' / 'DejaVuSans.ttf'), size=size)


def demo_image(title, category, number, *, legacy=False):
    """Original labelled category cards, not product photographs or edited images."""
    background = ('#ece8d9', '#e1e9dc', '#e4e5ef', '#f1e2d6')[number % 4]
    image = Image.new('RGB', (800, 520), background)
    draw = ImageDraw.Draw(image)
    ink, accent = '#234c39', '#d4af78'
    font_at = ImageFont.load_default if legacy else demo_font
    draw.rounded_rectangle((35, 30, 765, 490), radius=28, outline=ink, width=3)
    draw.text((65, 52), 'TROLLADEL / FIKTIV DEMO', fill=ink, font=font_at(size=23))
    if category == 'transport':
        draw.rounded_rectangle((225, 175, 575, 265), radius=24, fill=ink)
        draw.polygon([(285, 175), (335, 120), (465, 120), (515, 175)], fill=ink)
        for x in (290, 510):
            draw.ellipse((x - 30, 240, x + 30, 300), fill=ink)
            draw.ellipse((x - 13, 257, x + 13, 283), fill=background)
    elif 'gitar' in title.lower():
        draw.ellipse((320, 195, 450, 315), fill=accent, outline=ink, width=4)
        draw.ellipse((337, 155, 433, 240), fill=accent, outline=ink, width=4)
        draw.rectangle((375, 105, 395, 220), fill=ink)
        draw.ellipse((368, 215, 402, 249), fill=ink)
    elif category == 'tools':
        draw.rounded_rectangle((275, 145, 510, 235), radius=15, fill=ink)
        draw.rectangle((395, 225, 455, 300), fill=ink)
        draw.rectangle((510, 168, 575, 201), fill=accent)
    elif category == 'garden':
        draw.line((400, 145, 400, 310), fill=ink, width=12)
        draw.ellipse((295, 160, 400, 220), fill=ink)
        draw.ellipse((400, 125, 505, 185), fill=ink)
        draw.polygon([(335, 265), (465, 265), (445, 325), (355, 325)], fill=accent)
    elif category == 'outdoors':
        draw.polygon([(250, 300), (400, 125), (550, 300)], fill=ink)
        draw.polygon([(365, 300), (400, 215), (435, 300)], fill=accent)
    elif category == 'cleaning':
        draw.rounded_rectangle((330, 200, 465, 300), radius=20, fill=ink)
        draw.arc((380, 125, 570, 280), 180, 350, fill=ink, width=12)
        draw.line((560, 220, 560, 300), fill=ink, width=12)
        draw.rectangle((525, 298, 595, 311), fill=accent)
    else:
        draw.rounded_rectangle((300, 150, 500, 290), radius=15, fill=ink)
        draw.line((300, 190, 500, 190), fill=accent, width=5)
        draw.line((400, 150, 400, 290), fill=accent, width=5)
    font = font_at(size=32)
    lines, line = [], ''
    for word in title.split():
        candidate = (line + ' ' + word).strip()
        if draw.textlength(candidate, font=font) > 670:
            lines.append(line)
            line = word
        else:
            line = candidate
    lines.append(line)
    for index, line in enumerate(lines):
        draw.text((65, 350 + index * 39), line, fill=ink, font=font)
    draw.text((65, 450), CATEGORIES[category] + ' / illustrasjon', fill=ink, font=font_at(size=20))
    stream = io.BytesIO()
    image.save(stream, 'PNG')
    return stream.getvalue()


def refresh_demo_images():
    """Opt-in repair of exact known generated cards. Never overwrite any image.

    Existing user-edited titles/covers are skipped. Old bytes remain recoverable;
    the database only changes the cover pointer on unchanged synthetic listings.
    """
    db = get_db()
    uploads = Path(current_app.config['UPLOAD_FOLDER'])
    created = []
    changed = 0
    db.execute('BEGIN IMMEDIATE')
    try:
        for index, (title, category, _, _) in enumerate(ITEMS):
            old = f'trolladel-fictional-v1-{index + 1:02d}.png'
            rows = db.execute('SELECT id FROM items WHERE image=? AND title=? AND category=?', (old, title, category)).fetchall()
            path = uploads / old
            if not rows or not path.is_file() or path.read_bytes() != demo_image(title, category, index, legacy=True):
                continue
            new = f'trolladel-fictional-v2-{index + 1:02d}.png'
            destination = uploads / new
            image_bytes = demo_image(title, category, index)
            if destination.exists():
                if destination.read_bytes() != image_bytes:
                    raise FileExistsError('Et eksisterende bilde kan ikke overskrives: ' + new)
            else:
                with destination.open('xb') as stream:
                    created.append(destination)
                    stream.write(image_bytes)
            changed += db.execute('UPDATE items SET image=? WHERE image=? AND title=? AND category=?', (new, old, title, category)).rowcount
        db.commit()
        return changed
    except Exception:
        db.rollback()
        for path in created:
            path.unlink(missing_ok=True)
        raise


def add_demo_data():
    db = get_db()
    uploads = Path(current_app.config['UPLOAD_FOLDER'])
    created = []
    if len(NAMES) != 30 or len(ITEMS) != 80:
        raise ValueError('Demopakken må inneholde nøyaktig 30 personer og 80 gjenstander.')
    db.execute('BEGIN IMMEDIATE')
    try:
        db.execute('CREATE TABLE IF NOT EXISTS demo_batches (batch TEXT PRIMARY KEY, users_added INTEGER NOT NULL, items_added INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        if db.execute('SELECT 1 FROM demo_batches WHERE batch=?', (BATCH,)).fetchone():
            db.commit()
            return 0, 0
        # Abort if a username has been manually used; never adopt/change that account.
        users = []
        for number, name in enumerate(NAMES, 1):
            username = f'demo{number:02d}'
            user = db.execute('INSERT INTO users(username,name,password_hash,contact) VALUES(?,?,?,?)',
                              (username, name + ' Eksempel (fiktiv)', generate_password_hash('Demo26!'), username + '@example.invalid'))
            users.append(user.lastrowid)
        # Fixed permutation keeps the newest catalogue varied instead of one category.
        for index in ((position * 37) % len(ITEMS) for position in range(len(ITEMS))):
            title, category, daily_nok, detail = ITEMS[index]
            owner_index = index % len(users)
            area_index = 0 if owner_index < 8 else 1 + (owner_index - 8) % (len(AREAS) - 1)
            area, latitude, longitude = AREAS[area_index]
            filename = f'trolladel-fictional-v1-{index + 1:02d}.png'
            destination = uploads / filename
            if destination.exists():
                raise FileExistsError(f'Demobildet finnes allerede: {filename}; ingen eksisterende fil overskrives.')
            image_bytes = demo_image(title, category, index)
            # Track only files successfully created by this call, including write failure.
            with destination.open('xb') as stream:
                created.append(destination)
                stream.write(image_bytes)
            description = ('FIKTIV DEMOOPPFØRING. ' + detail +
                           ' Oppdiktet pris, person og kartområde; ingen faktisk tilgjengelighet.' +
                           ' Dette er testinnhold for søk, kart og lån, ikke et ekte tilbud.')
            if category == 'transport':
                description += ' Ingen førerkort-, forsikrings- eller kjøretøyverifisering er utført i demoen.'
            db.execute('INSERT INTO items(owner_id,title,description,condition,area,image,daily_price_ore,category,latitude_tenths,longitude_tenths) VALUES(?,?,?,?,?,?,?,?,?,?)',
                       (users[owner_index], title, description, 'God stand (fiktiv demo)',
                        area + ' (fiktivt demoområde)', filename, daily_nok * 100,
                        category, latitude, longitude))
        db.execute('INSERT INTO demo_batches(batch,users_added,items_added) VALUES(?,?,?)', (BATCH, len(users), len(ITEMS)))
        db.commit()
        return len(users), len(ITEMS)
    except Exception:
        db.rollback()
        for destination in created:
            destination.unlink(missing_ok=True)
        raise


if __name__ == '__main__':
    from . import create_app
    from .catalogue_demo import add_catalogue_examples
    app = create_app()
    with app.app_context():
        people, items = add_demo_data()
        extra, recategorized = add_catalogue_examples()
        print(f'Lagt til {people} fiktive personer og {items + extra} gjenstander. '
              f'{recategorized} demooppføringer sortert i nye kategorier.')
