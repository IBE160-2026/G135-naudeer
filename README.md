# TrollaDel - IBE160, gruppe G135

TrollaDel er en skoleprototype for å finne, låne og leie gjenstander i et nærområde. Prosjektet er utviklet med KI etter Brede Nebb Naudeers valg og tilbakemeldinger. Arbeidsfordeling, feil og faktiske kontroller er dokumentert i [utviklingsloggen](docs/PROCESS_LOG.md).

## Installer og kjør lokalt

Forutsetninger: Python 3.11 eller nyere med pip og venv. Prosjektet har tidligere vært kjørt med Python 3.12. Første installasjon krever nettverk for avhengighetene. Ingen konto, API-nøkkel, betaling eller ekstern database trengs for lokal kjøring.

Pakk ut ZIP-en. Åpne PowerShell i mappen `TrollaDel`, som inneholder denne README-filen:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m flask --app trolladel init-db
.venv/Scripts/python.exe -m flask --app trolladel run --host 127.0.0.1 --port 5173 --no-debugger --no-reload
```

Åpne http://127.0.0.1:5173 i nettleseren. Stopp med Ctrl+C. Kommandoen lytter bare på denne PC-en. På macOS/Linux brukes `python3` og `.venv/bin/python` i stedet; disse alternativene er ikke kontrollert i denne leveringsøkten.

For en rikere, isolert demo med fiktive gjenstander og samfunnsinnlegg, stopp først den vanlige serveren og kjør:

```powershell
.venv/Scripts/python.exe -m trolladel.preview --port 5173
```

Hver preview får en ny mappe under `instance/marketplace-preview-*`, uten å kopiere eksisterende database eller nøkler. Preview lager også eksempler fra den nyere kategoriimporten. Vanlig `init-db` er additiv og nullstiller ikke eksisterende data.

## Prøv hele låneforløpet

Alle kontoene er fiktive og bruker demopassordet `Demo26!`:

| Konto | Rolle i dette eksemplet |
|---|---|
| astrid | Eier startdrillen |
| bjorn | Ber om lån |
| celine | Uvedkommende tredjepart i låneeksemplet |

1. Logg inn som `bjorn`, åpne startdrillen og velg datoer fra dagens dato eller senere. Be om lån.
2. Logg ut, logg inn som `astrid` og åpne **Mine lån**. Godkjenn og registrer henting.
3. Som `bjorn`: meld tilbakelevering. Som `astrid`: bekreft tilbakelevering etter kontroll.
4. Prøv også avslag, avlysning og to forespørsler som overlapper. Forespørsler reserverer først ved godkjenning. Start- og sluttdagen er inkludert. Et forsinket hentet lån blokkerer nye godkjenninger og henting til eieren bekrefter retur.

Kontakten og samtalen til et lån er begrenset til deltakerne. `celine` kan ikke lese et annet kontopars private låneopplysninger. Dette er kontoseparasjon i en demo, ikke verifiserte personidentiteter.

## Hva som finnes

Kjerne: innlogging, opprette og redigere egne oppføringer, lån/leie med statusforløp, datakollisjonsvern, henting og bekreftet retur. Utvidelser: dagspris og låst totalpris, opptil seks bilder, norske tegn, kategori-/område-/pris-/datosøk, favoritter og deltakermeldinger.

Kartet viser bare grove områdepunkter, ikke presise hentesteder. Når kartet åpnes, hentes kartbilder fra OpenStreetMap; IP-adresse og kartområdet deles da med kartleverandøren. Katalogen kan brukes uten å åpne kartet. Leaflet-koden og lisensen følger pakken lokalt.

En separat lokal samfunnsprototype har naboprat, vennetjenester, salgs-/gis-bort- og oppdragsinnlegg. Oppdragssvar er private demosvar. `astrid` får lokal moderatorrolle bare i den isolerte preview-kjøringen. Samfunnsdelen tvinges av i `PUBLIC_DEMO`; delte demokontoer gir ikke forsvarlig offentlig moderering.

Ingen virkelig betaling, depositum, forsikring, identitetskontroll eller bindende anbudsavtale utføres. Ingen produksjonssikkerhet eller landsdekkende drift er dokumentert. Ikke legg inn ekte personopplysninger.

## Tester

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m pip check
```

Tester bruker separate, midlertidige databaser. `pytest.ini` velger `instance/pytest-tmp` for testdata. Resultat og begrensninger for leveringskontrollen står først i [TEST_RESULTS](docs/TEST_RESULTS.md). Den bruker ny kodekopi og eksisterende prosjektmiljø; det er ikke en fersk nettverksinstallasjon av avhengighetene.

## Kode og dokumentasjon

| Sted | Innhold |
|---|---|
| `trolladel/` | Flask-app, SQLite-skjema, maler og statiske ressurser |
| `tests/` | Automatiserte tester av kjerneflyt og utvidelser |
| [PRD](PRD.md) | Krav, avgrensning og akseptansekriterier |
| [Product brief](product-brief.md) | Opprinnelig problem og valgt retning |
| [_bmad-output](./_bmad-output/implementation-artifacts/spec-trolladel-local-loan-journey.md) | Historisk implementeringsspesifikasjon |
| [Utviklingslogg](docs/PROCESS_LOG.md) | Bestillinger, valg, feil, rettelser og KI-bidrag |
| [Testresultater](docs/TEST_RESULTS.md) | Utførte kontroller med avgrensninger |
| [Historisk README](README_HISTORIKK.md) | Tidligere status og oppstartsbeskrivelser |
| `deploy/` | Tidligere, separat PythonAnywhere-oppsett; unødvendig for lokal kjøring |

Ved oppstart opprettes database, bilder og en ny tilfeldig sesjonsnøkkel under `instance/`. Disse følger ikke ZIP-en. Ingen ekte nøkler skal føres inn i repoet. Den offentlige PythonAnywhere-demoen har egen versjon og database; den er ikke oppdatert eller kontrollert av denne pakkingen.

Denne ZIP-en er en kildekodekopi uten `.git`, virtualenv, private tilbakemeldinger, opplastinger eller eksisterende runtime. Den dokumenterer ikke at siste kode er pushet til kursrepoet. Refleksjonsrapport og gjeldende leveringskrav i WISEflow må håndteres separat; det er ikke levert noe ved å lage pakken.


## Sesjonslogg

Når en oppgave eller økt avsluttes, bruk prosjektets eksisterende sesjonslogg-instruks i `.claude/skills/sesjonslogg/SKILL.md`: dokumenter Oppgave, Plan, Resultat og åpne punkter under `.logs/`.

## Historisk teknologireferanse

`.docs/planning-artifacts/architecture/technology.md` er en tidligere referanse om et annet nettsted, ikke arkitekturen til TrollaDel. Faktisk TrollaDel-arkitektur og oppstart er beskrevet her og i PRD.md. Den historiske filen er bevart.
