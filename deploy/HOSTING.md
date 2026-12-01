# Delt TrollaDel-test – publisert 11.10.2026

Oppdatert 07.11.2026: Den delte katalogen viser nå tre nye kategorier og
12 nye fiktive leieobjekter. Publisert forside viste 95 oppføringer ved
kontroll. Fem eksisterende tilbakemeldinger ble bevart. Endringen ble lagt
på den eksisterende vertsversjonen. Se utviklingsloggen for installasjon
og visuell kontroll.

Brukerens valg 11.10.2026: nettsiden skal kjøre uavhengig av egen PC. Behold
Flask/Jinja/SQLite; ingen redusert statisk kopi. PythonAnywhere EU Beginner er
valgt som gratis testvert. Konto, e-postbekreftelse og WSGI-oppsett er fullført.
Ingen betalt avtale, kortregistrering eller kjøpt domene.

## Faktisk drift og siste verifikasjon

- [Åpne TrollaDel](https://naudeer.eu.pythonanywhere.com/).
- [Tilbakemeldingsskjema](https://naudeer.eu.pythonanywhere.com/feedback).
- [Privat driftskontroll](https://eu.pythonanywhere.com/user/Naudeer/webapps/):
  kontroller utløp og bruk **Run until 1 month from today** månedlig.
  Kontrollpanelet viste første utløp **11.11.2026**. Verten opplyser at den
  sender fornyelsesmail én uke før; ingen egen ny automation er opprettet.
- Python 3.12, source/working directory `/home/Naudeer/trolladel`, virtualenv
  `/home/Naudeer/trolladel/.venv`. Flask 3.1.2, Pillow 11.3.0, tzdata 2025.2.
- WSGI `/var/www/naudeer_eu_pythonanywhere_com_wsgi.py` legger kilderoten på
  sys.path, setter TROLLADEL_PUBLIC_HOST til `naudeer.eu.pythonanywhere.com`
  og importerer `application` fra `deploy.wsgi`. Ingen app.run/devserver.
- Bare `/static/` mappes til `/home/Naudeer/trolladel/trolladel/static`.
  Database, sesjonsnøkkel, feedback og upload-mappe er ikke statisk eksponert.
  Egen database er `instance/shared-demo/trolladel.sqlite` under kilderoten.
- Force HTTPS er lagret og faktisk HTTP-besøk videresendt til HTTPS.
- Kildepakken har 32 filer/88165 byte. SHA256:
  `9a85a5af435dc586ae64e087cb7e1a7b8a640cebf021b696775a891584eca6cb`.
  Opplastet ZIP har samme hash som lokal pakke; alle 32 utpakkede filer ble
  byte-sammenlignet med ZIP-en og samsvarte. Senere lokale dokumentasjons-
  oppdateringer er ikke en ny kildeutrulling.
- Browserkontroll: 81/81 bilder lastet; innlogging som bjorn/astrid;
  forespørsel, melding, varsel, godkjenning, henting, avsluttet retur og
  lagret tilbakemelding. Til slutt utlogget forside.
- Serverens HTTPS Flask-testklient: login200, Secure/HttpOnly/SameSite=Lax,
  noindex/nofollow/noarchive. Tre private/list-stier ga404; dette er ikke
  en full sikkerhetsrevisjon. Se [testbevis](../docs/TEST_RESULTS.md).

Første oppstart kolliderte med den lange demoimportens SQLite-skrivelås.
Etter vellykket import og reload fungerte appen. Ved fremtidig import skal
den fullføres før reload/åpning, aldri nullstill en eksisterende database.
33 brukere/81 oppføringer. Intern funksjonstest etterlot ett tilbakelevert
lån, én tydelig merket melding og ett tydelig merket feedback-svar; dette
er ikke reelle avtaler eller brukervurderinger. Eksisterende lokale data er
beholdt og ikke lastet opp.

## Isolert data og adgang

- `trolladel.public_demo.create_public_demo` bruker egen datamappe,
  `instance/shared-demo`, egen sesjonsnøkkel og egne sikre HTTPS-cookies.
- Det lokale `instance/trolladel.sqlite`, brukeropplastinger, meldinger,
  tilbakekopier og sesjonsnøkkel skal **ikke** lastes opp.
- Ny tom database starter med tre fiktive kontoer og én illustrert drill.
  Kjør deretter `python -m trolladel.public_demo` eksplisitt for de 30 nye
  personene og 80 gjenstandene. Importen er idempotent; aldri nullstill
  databasen ved reload eller ny kildeutrulling.
- Alle demoidentiteter deles. Lån og meldinger er testdata som andre med samme
  konto kan se. Det er ingen personlig, privat brukerkonto eller betaling.
- Den åpne URL-en kan deles videre. `X-Robots-Tag: noindex, nofollow,
  noarchive` ber søkemotorer om å la være å indeksere; det er ikke tilgangskontroll.
- Ikke bruk ekte navn, bilder, kontaktdata, avtaler eller sensitiv tekst.

## Gjenta oppsett på en ny, tom vert

1. Brukeren oppretter/logg inn på egen konto og godtar selv kontovilkår.
   Velg Beginner (€0), ikke Developer eller annen betalt plan.
2. Last opp og pakk ut source-only-arkivet fra `deploy/package_demo.py` i en
   tom katalog. Kontroller arkivlisten først. Ingen `.git` eller skolefiler.
3. Opprett Python-virtualenv med en støttet Python 3.11+ og installer
   `deploy/requirements.txt` i vertens Bash-konsoll. Ikke kjør Flask-devserver.
4. Sett opp en manuelt konfigurert WSGI-webapp. Legg kildekatalogen på
   `sys.path` i vertens WSGI-fil. Sett `os.environ['TROLLADEL_PUBLIC_HOST']`
   til **faktisk tildelt hostname**, uten skjema/sti, før
   `from deploy.wsgi import application`. Sett samme miljøverdi i konsollen
   før demoimport. Eventuell alternativ TROLLADEL_PUBLIC_DATA må være en
   egen varig privat katalog, ikke gammel lokal instance.
5. Konfigurer virtualenv og /static/ til kildekatalogens trolladel/static.
   **Ikke** map /instance/, /uploads/, feedback-DB eller hele prosjektroten
   som offentlig statisk katalog. Bilder leveres via eksisterende bilderute.
6. Skru på HTTPS og vertens Force HTTPS. Reload webappen. Bruk den faktiske
   HTTPS-adressen. Cookies virker bevisst ikke på ren HTTP.
7. Test uten PC-server: katalog/bilder, innlogging, lån/retur, meldinger og
   tilbakemelding; sjekk cookie Secure og at feedback ikke har offentlig
   lese- eller list-endepunkt. Sammenlign arkiv/filtilstand med lokal kilde.
   Publisering kan først kalles ferdig etter verifisert fungerende URL.

## Tilbakemeldinger og drift

Tilbakemeldinger lagres i separat vertsdatabase, i tabellen feedback. Den
har ingen offentlig lese-/list-rute eller tilgang fra demokontoene.
Operatøren kan hente vurdering/tekst/tidspunkt gjennom vertens private
fil-/databaseverktøy. Ingen nettleser-localStorage som eneste svarlagring.
Skjemaet lagrer ikke IP eller kontaktfelt, men driftstjenesten kan ha
tekniske IP-logger. Gjentatte POST-er fra samme skjema dupliseres ikke.
Maks fem svar per tilfeldig nettleserkode på ti minutter. Dette er en enkel
testsperre, ikke botvern: ny cookie/ny nettleser kan omgå den. Ha få inviterte
testere; steng testwebappen ved misbruk. Ingen garanti om permanent gratis
drift, oppetid eller egnethet for ekte utlån.

Før skolebruk/produksjon trengs mer omfattende sikkerhet, ekte identiteter,
adgangskontroll, personvern, sikkerhetskopier og skalerbar datalagring. Ingen
skoleinnlevering eller GitHub-push er utført her. Den isolerte testdemoen er
publisert; ingen ekte brukertjeneste er lansert.

## Verifiserte provider-kilder 11.10.2026

- https://help.pythonanywhere.com/pages/FreeAccountsFeatures/ – én webapp,
  én worker, 512 MiB, én måneds utløp; må fornyes i kontrollpanelet.
- https://help.pythonanywhere.com/pages/KindsOfDatabases – SQLite tilgjengelig
  for alle, men verten anbefaler det ikke som produksjonsdatabase.
- https://eu.pythonanywhere.com/pricing/ – Beginner €0, gratis SSL.
- https://help.pythonanywhere.com/pages/Flask/ – eksisterende Flask-app med
  manuell WSGI-konfigurasjon og matchende virtualenv/Python.

Dette er et lite testoppsett med bevarte SQLite-funksjoner, ikke en anbefaling
om å lansere en nasjonal utleietjeneste på gratisnivået.
