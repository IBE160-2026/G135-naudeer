"""Explicit fictional examples, only used by the isolated preview command."""
from flask import current_app

from .db import get_db

EXAMPLES = [
    ('trolla','discussion','Hva savner vi i nærmiljøet?',
     'FIKTIV SAMTALE: Et rolig sted for forslag til møteplasser og små aktiviteter. Hva ville gjort nabolaget hyggeligere?',None),
    ('trolla','help_need','En hjelpende hånd i hagen?',
     'FIKTIVT BEHOV: Kunne noen hjulpet til med å flytte et par lette plantekasser? Lav risiko, uten betaling eller private adresser.',None),
    ('trolla','help_offer','Jeg kan hjelpe med enkel sykkelpleie',
     'FIKTIVT TILBUD: Viser gjerne hvordan man rengjør og smører et kjede. Ingen verkstedgaranti eller sikkerhetskontroll.',None),
    ('trolla','job','Ønsker forslag til en enkel plantekasse',
     'FIKTIVT OPPDRAG: En liten, løs plantekasse av tre. Beskriv et tenkt forslag og valgfri totalpris i et privat demosvar. Ingen bestilling eller bindende anbud.',None),
    ('trolla','sale','Akustisk gitar ønsker et nytt hjem',
     'FIKTIV SALGSOPPFØRING: En øvingsgitar med noen bruksspor. Dette er skoledata, ikke en faktisk gitar som selges.',45000),
    ('trolla','giveaway','Små stiklinger gis bort',
     'FIKTIV GIS-BORT: Et par grønne stiklinger. Ingen pris eller faktisk utlevering; bruk kommentarfeltet til å prøve samtalen.',None),
    ('trolla','event','En rolig gåtur og en prat',
     'FIKTIV AKTIVITET for voksne: En lavterskeltur i nærområdet. Ingen ekte tid, deltakerliste eller offentlig arrangement opprettes.',None),
    ('trolla','discussion','Bokprat uten Facebook',
     'FIKTIV SAMTALE: Del en oppdiktet bokanbefaling eller idé til en bokkveld. Man trenger ikke barn i aktivitet for å delta i nabolaget.',None),
    ('molde','discussion','Flere møteplasser i Molde?',
     'FIKTIV IDÉTRÅD: Hvordan kan voksne naboer møte hverandre på en uformell måte? Kun testinnhold.',None),
    ('trondheim','help_offer','En vennlig hånd med digitale småting',
     'FIKTIV VENNETJENESTE: Forklarer gjerne enkle nettleserfunksjoner. Ikke del passord, kontoer eller personlig informasjon.',None),
    ('oslo','giveaway','En liten bokhylle gis bort',
     'FIKTIV TESTOPPFØRING: En hylle for bøker. Ikke ekte tilbud eller henting.',None),
    ('bergen','event','Idé til en voksen brettspillkveld',
     'FIKTIV AKTIVITETS-IDÉ: En hyggelig kveld med enkle brettspill. Ingen faktisk dato, adresse eller påmelding.',None),
    ('tromso','discussion','Naboprat i Tromsø',
     'FIKTIV SAMTALE: En test av norske tegn og områdevalg: æ, ø og å. Ikke en etablert lokal gruppe.',None),
]


def seed_community_demo():
    if current_app.config['PUBLIC_DEMO'] or not current_app.config['COMMUNITY_ENABLED']:
        return 0
    db = get_db()
    db.execute('BEGIN IMMEDIATE')
    inserted = 0
    try:
        users = db.execute('SELECT id FROM users WHERE username IN (?,?,?) ORDER BY id',
                           ('astrid','bjorn','celine')).fetchall()
        if len(users)!=3:
            raise ValueError('Demokontoene må finnes før samfunnseksemplene legges inn.')
        for number, (place,kind,title,body,price) in enumerate(EXAMPLES):
            token = f'fictional-community-20261013-{number:02d}'
            if db.execute('SELECT 1 FROM community_posts WHERE submission_token=?',(token,)).fetchone():
                continue
            db.execute('INSERT INTO community_posts(author_id,submission_token,place,kind,title,body,price_ore) '
                       'VALUES(?,?,?,?,?,?,?)', (users[number%3]['id'],token,place,kind,title,body,price))
            inserted += 1
        db.commit()
    except Exception:
        db.rollback()
        raise
    return inserted
