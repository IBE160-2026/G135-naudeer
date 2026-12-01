# Gruppe G135

Gjeldende kravgrunnlag: [TrollaDel PRD](PRD.md), samlet 2. november til gjennomgang før lærerens ønskede PRD-mål 5. november. Historiske utkast og testresultater er bevart; dette er ikke en ny publisering eller sluttinnlevering.

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Medlemmer

- Brede Nebb Naudeer

## TrollaDel – lokal og delt demonstrasjon

### Nabolaget – lokal samfunnsprototype 13. oktober 2026

**Avgrenset finpuss ferdig 13. oktober:** Lokale samtaler/vennetjenester, separate salgs-/gis-bort-/oppdragsinnlegg, private demosvar, moderering, forfatterstyrt tekstretting og kontrollert innloggingsretur er implementert og gjennomgått. Endelig samlet suite: **286 bestått på 350,00 s**, exit0, basetemp instance/pytest-final-review-20261013. Dette er en verifisert skoleprototype med syntetiske testdata, ikke ferdig produksjonssikkerhet, ekte identiteter, bemannet moderering, reelle anbud/handel eller betaling. Brukerens gjennomgang og eventuell senere publisering er egne neste steg. Den offentlige PythonAnywhere-versjonen er ikke endret.

**Tekstretting i lokal prototype:** Forfatteren kan nå rette tittel og beskrivelse i sitt eget åpne, ikke-skjulte innlegg. Område, type, pris, forfatter og eksisterende svar endres ikke her. Eldre skjemaer kan ikke overskrive nyere tekst eller en mellomliggende lukking/moderering; ved versjonskonflikt beholdes utkastet, og du må lese siste versjon før ny lagring. Publikum ser at teksten er rettet, og at svar kan være eldre. Endringsloggen lagrer bare konto/post/versjon/tid, ikke en full historikk av tidligere tekst. Dette gir ikke en bindende handel eller avtale. Testet lokalt; ikke publisert. Neste planlagte økt er avsluttende gjennomgang, ikke stadig flere funksjoner.

**Lokal innloggingsfinpuss 13. oktober:** Innloggingslenker husker nå den valgte lokale siden, området og støttede søkefiltre/datoer. Feil passord beholder målet i skjemaet, men aldri passordet. Etter vellykket innlogging kommer du tilbake uten automatisk å sende kommentar, tilbud, favoritt eller låneforespørsel. Kun navngitte lokale navigasjonssider er tillatt; eksterne adresser, login/logout, API-er, handlingsadresser og moderatorflater faller tilbake til katalogen. Den valgte siden kontrollerer fortsatt eierskap og deltakerrettigheter. Dette er en lokal forbedring, ikke publisert.

**Nabolaget** er en separat del av den lokale nettsiden, ikke en endring av skoleprosjektets opprinnelige minimumskrav. Velg Trolla eller ett av fem andre eksempelområder, søk og filtrer mellom Naboprat, Trenger hjelp, Tilbyr hjelp, Oppdrag, Til salgs, Gis bort og Aktiviteter. Dette er områdevalg, ikke verifisert bosted, medlemskap eller ferdig landsdekkende tjeneste. Aktiviteter er idéinnlegg, ikke en kalender eller faktisk påmelding.

Innlogging trengs for å skrive. Andre innlegg har offentlige kommentarer; oppdrag bruker **private demosvar**, som bare svareren og innleggets forfatter kan se. Valgfri pris er et fiktivt totalprisforslag, ikke leie per dag. Ett aktivt demosvar per konto kan oppdateres; det finnes ikke bindende aksept, anbudskontrakt, betaling, levering eller bekreftelse av fagkompetanse. Salgs-/gis-bort-innlegg er tekstbaserte, ikke en ferdig handelsflyt med produktbilder eller checkout. Lån og leie forblir i den eksisterende gjenstandskatalogen.

Forfatteren kan avslutte, gjenåpne eller trekke tilbake sitt innlegg uten sletting. Tekstretting beskrevet ovenfor gjelder bare åpne og synlige innlegg. Rapportering legger en privat rapport i lokal kø, ikke automatisk skjuling eller ekstern varsling. Bare moderator-ID-er fra serverkonfigurasjonen kan gjennomgå rapporter, lese en skjult offentlig tråd og skjule/gjenåpne den. Moderatorrollen gir ikke tilgang til andres private oppdragssvar eller rett til å redigere andres tekst. Alle status-/moderering-/svar-/redigeringshandlinger bruker POST med CSRF; oppretting og kommentarer har duplikatvern. Høyst 15 faktiske tekstrettinger per konto på ti minutter er tillatt. Dette er begrenset demovern, ikke et ferdig botvern eller bemannet moderering.

Samfunnsdelen er **tvunget av når PUBLIC_DEMO er på**, også hvis COMMUNITY_ENABLED settes til true. Dagens delte PythonAnywhere-side er uendret. Delte fiktive kontoer kan ikke brukes som ekte personidentiteter eller reell moderatorstyring; samfunnsdelen må ikke publiseres før dette er løst og brukeren har gjennomgått prototypen.

For demonstrasjon brukes den isolerte preview-kommandoen nedenfor. Den legger nå eksplisitt til13 merkede syntetiske samfunnsinnlegg og lar **astrid** være moderator kun i den nye isolerte runtime-mappen. Vanlig app har ingen moderator som standard, og legger ikke inn samfunnseksempler automatisk. Bruk bare fiktive voksne og tekst. Ikke legg inn adresser, telefonnumre, navn/bilder av andre eller ekte oppdrag. Kontoene, aktivitetsgrensene og moderatorrollen er ikke produksjonsegnet.

Planlagte lokale finpussøkter i denne chatten ble avsluttet etter den avgrensede gjennomgangen 13. oktober, før den opprinnelige tidsgrensen. Den midlertidige automasjonen trolladel-finpuss-til-i-morgen er slettet; innebygd verktøy bekreftet deleteStatus=deleted. Ingen publisering, push, kjøp eller innlevering er gjennomført. Videre arbeid starter først med brukerens vurdering; se [utviklingsloggen](docs/PROCESS_LOG.md).

### Ny lokal forbedring – 13. oktober 2026

Ny markedsplassforside med grønn/krem/oransje profil, kategorisnarveier, avtakbare søkefiltre og tydeligere gjenstandskort. Datoer kan velges i søket: kjente overlappende godkjente/hentede lån og forsinkede hentede lån skjules. Ventende forespørsler reserverer ikke. Begge datoene teller i totalprisen; valgt periode følger videre til detaljsiden. Offentlig dato-/prissjekk viser ingen låntakere, lånehistorikk eller kontaktopplysninger. Ledighet er et øyeblikksbilde, og den eksisterende transaksjonskontrollen ved godkjenning gjelder fortsatt.

Innloggede demokontoer kan lagre/fjerne favoritter med hjertet og finne dem igjen under **Favoritter**. Endring krever POST, gyldig sesjon og sikkerhetskode; gjentatt lagring oppretter ikke duplikater. Favoritter tilhører kontoen, ikke personen foran skjermen. På delt testdemo deler derfor alle som bruker samme fiktive konto også favorittene. Ny tabell opprettes additivt, uten å nullstille tidligere data.

Denne forbedringen er **kun lokal, ikke publisert på PythonAnywhere eller levert/pushet til GitHub**. Historiske publiseringsopplysninger nedenfor gjelder tidligere versjon. Vi har ikke innført ekte betaling, verifisering, forsikring, vurderinger eller automatiske prisvarsler.

For en helt isolert utprøving med nye fiktive data:

```powershell
.venv/Scripts/python.exe -m trolladel.preview --port 5173
```

Dette lager en ny `instance/marketplace-preview-*` hver gang, med egen database, bilder og nøkkel og kun syntetiske startdata. Den kopierer ikke tidligere data eller hemmeligheter. Serveren lytter bare på 127.0.0.1 og har ikke debugger/reload. Stopp med Ctrl+C; testdata beholdes som lokal historikk. Vanlig oppstartskommando nedenfor bruker fortsatt den eksisterende lokale databasen. Se [utviklingslogg](docs/PROCESS_LOG.md) og [testbevis](docs/TEST_RESULTS.md).

En norsk nettside med Flask, Jinja og SQLite for hele lånereisen: legg til en gjenstand, be om datoer, godkjenn eller avslå, registrer henting og bekreft tilbakelevering. Demonstrasjonen bruker fiktive voksne og gjenstander. Det er ikke en tjeneste godkjent av Trolla IL.

Delt testdemo er publisert 11.10.2026 på [TrollaDel](https://naudeer.eu.pythonanywhere.com/), uavhengig av den lokale PC-en. Den har separat database, bilder og sesjonsnøkkel; gamle lokale data er ikke lastet opp. Dette er en åpen, videresendbar testadresse med delte fiktive kontoer, ikke private personkontoer eller ekte utleie. [Gi tilbakemelding](https://naudeer.eu.pythonanywhere.com/feedback) lagrer svar privat hos verten. Gratis webapp må fornyes månedlig; kontrollpanelet viser første utløp 11.11.2026. Se [driftsoppsettet](deploy/HOSTING.md) og [testresultatene](docs/TEST_RESULTS.md). Tidligere omtale av «lokal demo» nedenfor beskriver det lokale utviklingsløpet.

### Start på Windows (PowerShell)

Krav: Python 3.11 eller nyere (verifisert med 3.12.14), med pip og venv. Kjør fra prosjektmappen. Nettverk trengs for første installasjon, men ingen konto, betalt tjeneste eller API-nøkkel er nødvendig.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m flask --app trolladel init-db
.venv/Scripts/python.exe -m flask --app trolladel run --host 127.0.0.1 --port 5173 --no-debugger --no-reload
```

Åpne [lokal demo](http://127.0.0.1:5173). Stopp serveren med Ctrl+C. Ikke slå på debug eller eksponer serveren offentlig. `tzdata` i requirements gir Europe/Oslo-kalenderdatoer også på Windows.

På macOS/Linux brukes `python3 -m venv .venv` og `.venv/bin/python` i stedet for Windows-stien i resten av kommandoene. Dette er dokumenterte alternativer; de er ikke kjørt på de operativsystemene i denne økten.

### Fiktive kontoer og en hel lånereise

| Brukernavn | Fiktiv person | Passord |
|---|---|---|
| astrid | Astrid Eksempel, eier startgjenstanden | Demo26! |
| bjorn | Bjørn Eksempel | Demo26! |
| celine | Celine Eksempel | Demo26! |

Logg inn som `astrid` for å legge til eller endre en gjenstand. Logg ut, og logg inn som `bjorn` for å be om lån av drillen med dagens dato som start. Logg inn som `astrid`, åpne Mine lån, godkjenn og registrer henting. Som `bjorn` kan du melde tilbakelevering. Som `astrid` bekrefter du tilbakelevering etter kontroll. Rapporteringshendelsen alene avslutter ikke lånet.

Begge datoene i et lån er inkludert; to lån kan ikke dele samme dag. Forespørsler reserverer ingenting før godkjenning. Et forsinket hentet lån blokkerer nye godkjenninger og henting til eieren bekrefter retur. Private fiktive kontaktopplysninger vises bare til deltakerne i godkjente, hentede og tilbakeleverte lån.

### Tester og data

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m pip check
```

Testene bruker egne midlertidige databaser og en kontrollert klokke. `pytest.ini` holder testdata i `instance/pytest-tmp`; pytest erstatter bare denne testmappen ved neste kjøring. Se [faktiske testresultater](docs/TEST_RESULTS.md) og [utviklingslogg](docs/PROCESS_LOG.md) for utførte kontroller og begrensninger.

Første oppstart lager database, illustrert startbilde og en tilfeldig sesjonshemmelighet under ignorerte `instance/`. `init-db` legger bare til startdata når databasen er tom og sletter aldri eksisterende data. Fra 11. oktober legger oppstarten til manglende prisfelt i én transaksjon; gamle oppføringer og lån beholdes med pris 0. Det finnes ingen destruktiv reset-kommando. For en ny demo: stopp serveren og flytt hele `instance/` til en navngitt sikkerhetskopi utenfor repoet; start deretter på nytt. Ikke slett eller flytt data mens serveren kjører. Gamle bilder etter vellykket bilderedigering bevares i `instance/uploads`; kun aktive oppføringsbilder kan hentes gjennom nettsiden.

Passord lagres som hasher. Sesjoner er signerte, HttpOnly og SameSite=Lax med to timers levetid. Lokal HTTP bruker ikke Secure-cookie; offentlig HTTPS, drift, migreringer og en egen sikkerhetsgjennomgang må behandles som et separat prosjekt. V1 har ikke registrering, søk, betaling, administratorverktøy, ekte kontaktinformasjon eller eksterne varsler. Ingen deltakertest eller offentlig pilot er gjennomført eller påstått.

### Leiepris i den lokale demoen – 11. oktober 2026

Ved oppretting eller redigering velger eieren **Gratis utlån** eller **Leie per dag**. Dagsprisen angis i kroner med høyst to desimaler (komma eller punktum), fra 0,01 til 99 999,99 kr. Gratis utlån forblir 0 kr. Start- og sluttdag teller begge: tre kalenderdager à 50,25 kr gir 150,75 kr.

Leietakeren velger datoer og trykker **Beregn totalpris**, ser totalsummen og bekrefter før forespørselen opprettes. Ved endret pris eller dato må den nye prisoversikten bekreftes igjen. Serveren beregner beløpet på nytt under databaselås; beløp lagres som heltallsøre på forespørselen og påvirkes ikke av senere annonseendringer. Den eksisterende flyten for godkjenning, henting, retur, avlysning, personvern og dobbeltbooking brukes videre.

Dette er bare prisvisning og en fiktiv avtale. Ingen penger trekkes, ingen betaling registreres og ingen depositum, gebyrer, belastning eller refusjon utføres. Før virkelig betalt utleie må betalingsløsning og vilkår vurderes separat. Det er ikke publisert en testlenke.

### Finn ting, kart og meldinger – 11. oktober 2026

Forsiden starter med **Hva trenger du?**. Søk i tittel/beskrivelse og velg område, kategori, gratis/leie, maksimal dagspris og prissortering. Under **Bla etter kategori** kan du bytte kategori og beholde øvrige søkefiltre. Område er et tekstsøk (for eksempel Trolla, Molde eller Oslo), ikke et automatisk adresseoppslag eller avstandsfilter. Søk og liste fungerer uten JavaScript. Kategorier velges når eieren legger ut eller endrer gjenstanden. Den eksplisitte demoimporten sorterer kjente fiktive oppføringer og legger til 12 nye. Øvrige eldre oppføringer beholdes som Annet inntil eieren velger en kategori.

Kart åpnes ved **Vis treffene på kart**. Leaflet 1.9.4 og BSD-lisensen ligger lokalt under `static/vendor/leaflet/`. Bare kartbilder hentes fra OpenStreetMap, og først når kartet åpnes. En personverntekst opplyser at dette deler IP-adresse og kartområdet med kartleverandøren. Bildeforespørsler sender origin-referrer; resten av appen beholder no-referrer. Grunnkartet krediteres synlig, bruker normal nettleser-cache og har ingen masse-/offline-nedlasting. [Leverandørens brukskrav](https://operations.osmfoundation.org/policies/tiles/) ble kontrollert 11. oktober; større kommersiell drift må ha en egnet kartleverandør og kan ikke baseres på en garantert gratis tjeneste.

Eieren velger valgfritt en kartplassering ved kartklikk eller **Bruk kartets sentrum** (piltaster flytter kartet). **Vis hele Norge** zoomer ut; nye valg starter nær Trolla. Kun koordinater avrundet til 0,1 grad lagres, som heltall tideler. Dette er en grov områdeindikasjon, ikke anonymitetsgaranti eller en hjemmeadresse. Like punkter grupperes med antall og lenker til oppføringene. Treff uten plassering finnes fortsatt i listen, og kartfeil har tekstlig fallback. Kartgrensene er et bredt rektangel rundt norske områder, ikke en verifisert landegrense. Ingen GPS, geokoding eller radius-/nærmest-sortering er implementert.

**Meldinger** i hovedmenyen viser antall uleste meldinger og endringer i lånene. Bare eier og låntaker kan se/sende i en samtale knyttet til et lån. **Merk samtalen som lest** eller sending av et svar markerer mottatte meldinger og hendelser som lest i denne samtalen; ren visning endrer ikke data. Meldinger endrer aldri avtalens status eller pris. Tider er tydelig merket UTC. Varsler oppdateres ved sidenavigasjon/reload, ikke som live push, SMS eller e-post. Bruk kun fiktiv tekst.

Norge-dekkende områdevalg og kartvisning i en lokal demo er ikke det samme som landsdekkende drift. Demoen starter med tre fiktive kontoer, lokal SQLite og loopback-server; den valgfrie demopakken nedenfor tilfører flere testkontoer. Ekte registrering, hosting, sikkerhets-/personvernarbeid, moderering, skalerbar søkeindeks, betalingsintegrasjon og varsling er separat videre arbeid. Ingen publisering er gjort.

### Utvidet fiktiv demopakke – 11. oktober 2026

```powershell
.venv/Scripts/python.exe -m trolladel.demo_data
```

Dette er en eksplisitt lokal innlegging, **ikke automatisk ved oppstart**. Pakken legger til 30 voksne fiktive personer (`demo01`–`demo30`, samme lokale demopassord `Demo26!`) og nøyaktig 80 nye gjenstander. Kontoenes navn er merket «Eksempel (fiktiv)» og kontaktfeltene bruker bare `example.invalid`. Eksisterende brukere, oppføringer, lån og meldinger endres ikke. En batchmarkør gjør gjentatt kjøring til en no-op; navne-/bildefilkonflikt avbryter i stedet for å overskrive. Importen er én transaksjon, med opprydding av kun bilder laget av det mislykkede forsøket. Prosesskrasj kan etterlate urefererte bildefiler; disse overskrives ikke automatisk ved nytt forsøk.

Gjenstandene inkluderer gitarer, piano, foto-/arrangementsutstyr, kjøkkenutstyr, driller og sager, rengjøringsmaskiner, hageredskap, turutstyr, sykler, biler, varebil og tilhenger. Eksisterende seks kategorier brukes. Områdene er Trolla og elleve andre norske byområder, med syntetiske grove kartpunkter som ikke er hjemmeadresser eller bekreftede hentesteder. Hver oppføring har en original, merket kategoriillustrasjon med tittel, ikke et produktfotografi. Prisene er fiktive; noen oppføringer er gratis. Alle nye personer får to eller tre oppføringer. Ingen lån, meldinger eller varsler legges til av importen.

Dette simulerer innhold, ikke ekte bilutleie eller verifisering av kjøretøy, førerkort, forsikring eller egnethet. Ikke eksponer den lokale databasen offentlig. Den separate delte testdemoen tillater bevisst samme fiktive kontoer for alle testere; bruk aldri ekte opplysninger der. Ta en konsistent SQLite-sikkerhetskopi før innlegging i en eksisterende demo; i utviklingsøkten ble dette gjort med SQLite backup-API, uten å nullstille databasen.

## Tilbakemeldinger og delt test (11.10.2026)

`/feedback` har et vurderings-/tekstskjema som også virker uten innlogging.
Svar lagres i SQLite, ikke offentlig eller bare i nettleseren. Det finnes ingen
offentlig lese-/list-rute. Ikke legg inn personopplysninger. Driftstjenesten kan
ha egne tekniske besøkslogger. Enkel grense på fem svar per nettleserkode per
ti minutter er ikke fullverdig botvern.

Delt nettdemo er **publisert og manuelt verifisert 11.10.2026** på
[PythonAnywhere EU](https://naudeer.eu.pythonanywhere.com/), med egen database,
bilder og sesjonsnøkkel. Bruker opprettet kontoen og godkjente kontovilkår;
KI-assistenten bekreftet e-post etter eksplisitt tillatelse og satte opp WSGI,
HTTPS og fiktive testdata. Katalogen har 33 fiktive personer og 81 gjenstander.
En intern test etterlot ett avsluttet lån, én merket testmelding og ett merket
testskjemasvar. Ingen betalt plan, innlevering eller GitHub-push. Se
[driftsoppsettet](deploy/HOSTING.md); månedlig fornyelse er nødvendig.

### Flere bilder og norske tegn

Oppdatert og kontrollert på den delte testnettsiden 12.10.2026. En gjenstand kan
ha opptil seks JPEG- eller PNG-bilder, hvert på høyst 5 MiB. Første bilde er
hovedbildet; detaljsiden har klikkbare miniatyrer. Ved redigering legges nye
bilder til, med valgfritt valg om å erstatte alle. For store filer varsles i
skjemaet, og teksten beholdes. Et midlertidig utkast i samme nettleserfane varer
opptil én time; det inneholder tekst, ikke bilder eller passord.

Norske tegn er verifisert i tekstfelt, lagring og søk. De genererte demokortene
bruker nå lokalt pakket DejaVuSans med lisens i static/fonts/LICENSE.txt,
fra [Matplotlib v3.10.7](https://github.com/matplotlib/matplotlib/tree/v3.10.7/lib/matplotlib/mpl-data/fonts/ttf).
Kjente, uendrede demokort ble reparert uten å overskrive brukeropplastinger.
Gamle bildefiler og eksisterende tilbakemeldinger er beholdt. Nettdemoen har
etter intern galleritest 83 gjenstander; dette er testinnhold, ikke ekte tilbud.
Se utviklingsloggen og testresultatene for databevaring, testdekning og backup.
