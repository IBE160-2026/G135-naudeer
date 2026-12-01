# TrollaDel – faktisk verifikasjon

## 1 desember 2026 - kontroll av rapportretting og etterregistrering

Den mottatte Word-filen er sammenlignet avsnitt for avsnitt med den rettede kopien. Nøyaktig ett avsnitt er endret, og antall avsnitt er likt. Originalens SHA256 er uendret etter arbeidet. Rettelsen gjelder FINN-formuleringen, ikke appkode. Ingen ny app-testkjøring er nødvendig eller påstått for denne tekstendringen. Tidligere samlet kontroll: 287 bestått. Brukerens beskrivelse av en tidligere prisfeil og fem personer er etterregistrert i PROCESS_LOG som brukeropplysning; ingen eksakt feilgrense eller historisk retting er rekonstruert som verifisert testbevis.


## 1 desember 2026 - samlet kontroll av leveringskopien

Ny samlet kjøring i en separat kildekodekopi: **287 bestått på 450,13 sekunder**, exit 0. Ingen appkode er endret i kopien. Testene ble kjørt med eksisterende prosjektmiljø (pytest 8.4.2), uten pytest-cache, med separate syntetiske databaser i test-runtime utenfor kodepakken. Dette er ikke en ny installasjon fra internett eller en ny manuell nettlesertest.

Kommando fra kodekopiens rot: `python -B -m pytest -q -p no:cacheprovider --basetemp=../test-runtime --tb=short`, der `python` var den eksisterende prosjekt-venvens Python. Tilsvarende testkommando for sensor etter installasjon er i README.

`pip check` bestod: No broken requirements found. Separat oppstartskontroll med Flask testklient og en helt ny lokal runtime: demoimport (30 brukere, 80 ting), kategoriimport (12 lagt til, 19 omkategorisert), 13 samfunnseksempler, totalt 33 kontoer og 93 ting. Katalog og innloggingsside svarte HTTP 200. `PRAGMA foreign_key_check` ga ingen rader. Ingen ekte brukerdata ble lest eller kopiert.

Hashkontroll bekreftet at alle 58 app-, test- og deploy-filer fra kildeutvalget var identiske med prosjektmappen. Alle relative lenker i ny README finnes. Et begrenset søk etter kjente mønstre for private nøkler, GitHub-token, AWS-tilgangsnøkler og sk-prefikser ga ingen treff i 63 tekstfiler på kontrolltidspunktet. Dette er ikke en garanti mot alle former for hemmeligheter eller en full sikkerhetsrevisjon.

Dokumentendringer: ny README i leveringskopien, gammel README bevart, og nye daterte loggoppføringer. Ingen endring av opprinnelig prosjektmappe, offentlig demo eller GitHub. Refleksjonsrapport utarbeides separat til brukerens gjennomgang. WISEflow er ikke bekreftet klar for IBE160 og ingen skolelevering er utført. Det åpne WISEflow-vinduet som lot seg lese tilhørte LOG255, med gruppenavn Naudeer trolla del. Nettleserstyringen stoppet senere fordi gjeldende nettadresse ikke kunne bekreftes.


## Delt katalog 7 november 2026

Vertsarkiv SHA256 `0f9f47a6769a005a881568c8835ecb04bd079133b247c2c856689bbd7be3a3e6` samsvarte med opplastet pakke. Preflight bekreftet seks kildefiler mot testet grunnlag. Installatøren rapporterte 12 nye oppføringer, 19 omkategoriseringer og fem eksisterende tilbakemeldinger bevart. Etter omstart av webappen viste HTTPS-forsiden alle tre nye kategorier, 95 treff og eksemplene fiolin, bagasjevogn og karaokesett. Klikk på Musikk og lyd ga ni treff og skjulte bagasjevognen.

Første visuelle kontroll fant at global navigasjonsstil begrenset kategoriområdet til én kolonne. Etter eksplisitt blokkvisning og omlasting bekreftet nettleseren sju kolonner ved 1280 piksler, ti valg og aktiv Musikk og lyd med ni treff. Skjermbilde: `TrollaDel-kategorier-publisert.jpg` i visualiseringsmappen. Den lokale kjøringen med 70 beståtte tester er dokumentert nedenfor. Layoutrettingen er kontrollert i nettleseren.

## Kategori og demoutvalg 7 november 2026

Målrettet kjøring av test_demo_data.py, test_marketplace.py, test_discovery_inbox.py og test_public_demo.py: **70 bestått på 140,99 sekunder**. Første forsøk med testdata under repoets instance-mappe stoppet med skrivetilgangsfeil. Ny kjøring brukte en separat skrivbar testmappe. Kjøringen verifiserer blant annet bevaring av en endret demooppføring, at gjentatt import ikke dupliserer, kategori kombinert med område og leiefilter, og at nytt illustrasjonsbilde leveres.

Separat Flask-kontroll av pakken mot den arkiverte vertsversjonen: 12 lagt til, 19 omkategorisert, gjentatt import 0, syntetisk tilbakemelding bevart, ingen fremmednøkkelfeil, filtrert HTTPS-svar og bilde HTTP 200. Installasjonspakken ble deretter kjørt i en frisk lokal kopi med kontroll av seks kildefiler før endring, privat backup, riktig importresultat og fungerende kategorisvar. Ingen live installasjon, visuell nettlesertest eller ny full suite er utført i denne økten.

## Dokumentkontroll 2 november 2026

PRD.md er samlet fra product brief, PRD_DRAFT, README og lærerens påminnelse 02.11. Konstanter kontrollert direkte i catalogue.py og __init__.py: MAX_IMAGES=6, enkeltbildegrense 5 MiB og MAX_CONTENT_LENGTH=32 MiB. PRD skiller kjernekrav fra utvidelser og lokal prototype fra drift/pilot. Ingen nye app-/brukertester kjørt og ingen appkode endret. Tidligere testresultater nedenfor er historiske. Første filendringsforsøk feilet på feil overskriftskontekst, uten delvis lagring; riktig kontekst lest før nytt forsøk. Utført av KI, avventer brukerens gjennomgang; ingen push/publisering/innlevering.

Avsluttende `git diff --check` kunne ikke kjøres: den lokale speilmappen ble ikke gjenkjent som work tree. Ingen git-metadata endret. Separat dokumentkontroll bestod: alle fire relative dokumentlenker finnes, F01–F12 og X01–X05 finnes, README peker til PRD.md, og PRD har ingen avsluttende whitespace. Dette erstatter ikke apptesting.

## Avsluttende gjennomgang 13 oktober 2026

Fokusert test_login_return.py etter headerretting: **47 pass på 56,71 s**, exit0, basetemp instance/pytest-final-nav-20261013. Endelig samlet suite: **286 bestått på 350,00 s**, exit0, basetemp instance/pytest-final-review-20261013. Dette omfatter tidligere loan/leie-/galleri-/pris-/discovery-/meldings-/feedback-/public-demo- og community-/login-/tekstredigeringstester, pluss tre nye navigation-cases. Ingen appkode endret etter verifikasjonen. Compileall og pip check bestod; sporet whitespace-kontroll ga kun tidligere LF/CRLF-varsler. No-index auth-/testfilkontroll hadde ingen whitespace-feil, exit1 fordi filer sammenlignes med NUL.

De tre nye tilfellene dekker login-header med valgt retur etter GET og feil passord, gjentatt klikk uten nested login og ekstern URL fortsatt erstattet med /. Ingen nye appfunksjoner eller permissive redirects.

Ny syntetisk browser-runtime marketplace-preview-igh7b99u: Trolla/Naboprat-filter og dobbel login-klikk beholdt valgt kontekst. Bjørn lagret én tydelig intern privat tilbudstekst med pris123,45. Celine/utlogget så ingen av delene, Astrid som oppdragsforfatter så dem, og eget redigeringsskjema hentet ikke private svar. Ingen virkelig kontrakt, handel, betaling eller personopplysninger. Ingen nye lån, kommentarer, rapporter eller eksterne meldinger.

Smal feed320/document305, felt/høyrekant268, regler block. Tab fra søk til type ga solid fokus. Eget redigeringsskjema390/document375, felt/høyrekant336; alle sju innloggede navkontroller44 px. Ingen observert horisontalt felt-/navoverløp. Kontrollerte warnings/errors var tomme. Ikke full tilgjengelighets-, kryssnettleser-, parallell-last- eller produksjonssikkerhetsrevisjon.

Read-only counts i ny preview: users33/items81/loans0/messages0/feedback0/favorites0/posts13/replies0/offers1/reports0/moderation0/edits0; foreign_key_check0. Tidligere lokale DB118784 byte og samme endringstid fra11.10 kl21.00.29. Egen server stoppet, egen fane lukket, viewport reset, port5173 uten lytter. Skjermbevis: C:/Users/brede/.codex/visualizations/2026/08/23/01a02f60-ead1-7641-a796-a1be60af9341/TrollaDel-sluttkontroll-20261013.png.

Avgrenset lokal prototype gjennomgått/verifisert. Den midlertidige automasjonen trolladel-finpuss-til-i-morgen er slettet; innebygd verktøy bekreftet deleteStatus=deleted. Ingen commit/push/publisering/innlevering. Delt nettside uendret, samfunnsdelen fortsatt av i PUBLIC_DEMO. Brukerens vurdering av nytte/brukervennlighet og eventuell videre drift er neste steg; det er ikke påstått ekte deltakerstudie eller produksjonsgodkjenning.

## Planlagt tekstrettingsfinpuss 13 oktober 2026

Ny tests/test_community_edit.py: **25 pass på 32,49 s**, exit0, basetemp instance/pytest-community-edit-20261013. Samlet suite: **283 pass på 345,97 s**, exit0, med basetemp instance/pytest-community-edit-full-20261013. Ingen appkode ble endret etter disse testkjøringene.

Tilfeller: Egen tittel/beskrivelse kan rettes med metadata; forfalsket forfatter/type/område/pris/status/skjuling endrer ikke disse feltene. Gyldig/manglende/for lang tekst, fiktiv-tekst-bekreftelse og ugyldig versjon; utkast beholdes uten delvis skriving. CSRF, ikke-innlogget tilgang, manglende innlegg, annen forfatter og moderator nektes. CLOSED/WITHDRAWN/hidden kan ikke redigeres. To åpne forfatterskjemaer og close/reopen eller hide/show avviser gammel versjon; dette er sekvensielle stale-skjema-tester, ikke en ny flertråds lastprøve. No-op lager ingen ekstra metadata; retry av virkelig endret gammel versjon gir 409. Tidligere offentlige svar og private tilbud holdes uendret med fortsatt kontoseparasjon. XSS escaping, GET uten endring, 15-endre-grense med rollback, additiv oppgradering av isolert gammel community-schema samt PUBLIC_DEMO-off.

Manuell syntetisk runtime marketplace-preview-6dkmof2p: Egen Astrid-tekst i innlegg 1 lagret som intern prøve med norske tegn; den offentlige siden viste merknad om tekstretting/eldre svar. Gammel fane fikk 409 med begge utkastfelt bevart, ingen lagreknapp og lenke til å lese siste versjon. Ingen kommentar, privat tilbud, rapport, lån, melding eller betaling i browseren. Ingen warnings/errors i de kontrollerte fanene.

Layout i redigeringsskjema: 390 px viewport/document375, panel338,67 og felt297,33/right336. 320 px/document305 og felt/right266. Ingen observert horisontalt overløp. Tab fra tittel til beskrivelse hadde outline solid. Ikke full tilgjengelighetsrevisjon eller virkelig deltakerprøve. Skjermbevis ligger i C:/Users/brede/.codex/visualizations/2026/08/23/01a02f60-ead1-7641-a796-a1be60af9341/TrollaDel-tekstredigering-20261013.png og TrollaDel-versjonsvern-20261013.png.

Compileall og sporet whitespace-kontroll bestod; bare tidligere LF/CRLF-varsler. No-index for de tre undersøkte nye/usporede filene gir exit1 på grunn av forskjell fra NUL, men ingen whitespace-feil. Browserbinding fra tidligere kjøring fantes ikke ved første oppslag; dokumentert binding løste dette før prøvehandlinger. Alle nye fokuserte app-tester bestod første gang.

Server avsluttet, begge egne faner lukket, viewport reset og port 5173 uten lytter. Tidligere lokale DB fortsatt 118784 byte/sist endret 11.10 kl. 21.00.29. Offentlig PythonAnywhere uendret. Bare syntetiske test-/previewdata brukt. Ingen commit/push/publisering/innlevering; avsluttende gjennomgang er fortsatt planlagt, ikke påstått fullført.

## Planlagt innloggingsfinpuss 13 oktober 2026

Fokusert ny testfil tests/test_login_return.py: **44 pass på 53,39 s**, exit0, med basetemp instance/pytest-login-return-20261013. Samlet suite: **258 pass på 312,08 s**, exit0, med basetemp instance/pytest-login-return-full-20261013. Ingen appkode ble endret etter disse kjøringene. Kun dokumentasjonen ble oppdatert etterpå.

Tilfeller: 12 tillatte lokale navigasjonsmål med dato-/område-/norsk søk; 25 utrygge eller ikke-tillatte mål faller tilbake til /. Test av feil passord/bevart retur/blankt passord, faktiske lenker fra forum og datofilter, 401-feilside med GET-retur, CSRF-krav og sesjonsrotasjon, ingen automatisk handling/databasemutasjon, tredjeparts lån/eierredigering fortsatt nektet, PUBLIC_DEMO fortsatt community-av og vanlig innlogging fortsatt katalogen. Testdatasett er egne midlertidige baser, ikke tidligere lokale eller publiserte data.

Nettleser: Isolert marketplace-preview-zk02erd0 med bare syntetiske eksempler. Tromsø/Naboprat → innloggingslenke → feil passord/400 → riktig demoinnlogging/302 → samme område/type/200. Ingen brukerinnhold eller avtale opprettet. Ingen warnings/errors i kontrollert fane. Skjermbevis: C:/Users/brede/.codex/visualizations/2026/08/23/01a02f60-ead1-7641-a796-a1be60af9341/TrollaDel-login-retur-20261013.png. Ikke ny responsiv-/tilgjengelighetsrevisjon eller virkelig brukerprøve.

Oppstartsfeil før tester: patchavslutning var ugyldig; testfil manglet derfor i første kjøring, som ga «no tests ran in 0.03s». Rettet patchformat før faktisk 44-testkjøring. Compileall bestod. Sporet whitespace-kontroll og no-index auth-/testfilkontroll viste kun LF/CRLF-varsler, ikke whitespace-feil. No-index exit1 betyr forskjell fra NUL. Ingen av disse kontrollene utgjør en full sikkerhetsrevisjon.

Preview stoppet, egen fane lukket og port 5173 uten lytter. Ingen viewportendring. Eksisterende lokale DB fortsatt 118784 byte, siste endring 11.10 kl. 21.00.29. Offentlig vert uendret. Lokal kode og logg, ikke commit/push/publisert/levert. Neste tekstredigeringssteg og sluttgjennomgang er planlagt, ikke gjennomført.

## Samfunnsprototype 13 oktober 2026 – andre utviklingsøkt

**Samlet suite:214 pass på278,59 s, exit0**, basetemp instance/pytest-community-full. Dette omfatter de tidligere164 testene og50 nye samfunnstester. Etter en siste ren CSS-retting (samtaleregler må ikke skjules på mobil) ga community/public-demo-filene **58 pass på69,28 s**, basetemp instance/pytest-community-final-style. Ingen annen appkode endret etter samlet kjøring. Compileall, node --check discovery.js og pip check bestod. Sporet git whitespace-kontroll: ingen feil, bare tidligere LF/CRLF-varsel; ikke alle usporede filer kontrollert.

Nye tilfeller: Alle7 typer, integer-øre salgspris/privat totalpris, gyldig/ugyldig felt og bevaring av tekst, sesjonsbasert forfatter/sender i stedet for forfalskede ID-er, CSRF/ikke-innlogget tilgang, opprettings-/kommentarduplicater, norsk casefold/sted/type/mine/paginering, SQL-verdier parameterisert, offentlige svar escaped og GET uten databaseaktivitet, tokens ikke flyttbare mellom tråder, private tilbud adskilt mellom kontoer, idempotent eget tilbud, ugyldig pris uten overskriving, lukket/tilbaketrukket/skjult status og foreldet skjema, private rapporter og serverkonfigurert moderator, skjul/show med audit, moderatorlesing av offentlig skjult tekst uten andres private tilbud, aktivitetsgrense, additive init uten radtap og tvunget community-off for delt PUBLIC_DEMO. Ingen produksjons- eller parallell-last-test på forumet påstått; eksisterende lånekonkurrrenstester inngår fortsatt i samlet suite.

Første samfunnskjøring:47 pass/1 feil på64,72 s. Testen relogget konto og mistet token, så korrekt400 ble mistolket som manglende409-lukkingsvern. To separate klienter rettet testen. Andre kjøring etter forbedret feilhåndtering/moderatorlesing:50 pass på67,59 s. Ikke skjult eller presentert som bestått førstegangskjøring.

Browser i ny lokal syntetisk runtime marketplace-preview-urn18ege:33 fiktive kontoer/81 ting/13 community-eksempler. Privat internt Bjørn-svar250,50 kr lagret i job4, men Celine så verken tekst eller beløp. Offentlig merket svar på boktråd8 synlig og med æøå. Privat merket rapport lagret uten automatisk skjuling. Astrid (kun lokalt konfigurert testmoderator) skjulte tråd8, som forsvant fra feed; deretter show, med begge handlinger loggført. Ett internt nytt help_offer-innlegg14 ble opprettet og lukket; nytt kommentarskjema ble borte. Ingen ekte tilbud, penger, kontrakt, melding til andre eller eksterne varsler.

UI-spots:1280/document1265, community-kolonner270+894.390/document375 og320/document305, én kolonne og ingen undersøkte felter utenfor skjermen. Sju navvalg44 px høye ved390, inkludert Logg ut. Samtaleregler synlig block ved390/320 etter CSS-retting. TROMSØ-søk ga riktig områdeinnlegg; Tab til kind-felt hadde outline solid. Ingen JS warning/error. Ikke en full WCAG-, skjermleser- eller kryssnettleserrevisjon.

Read-only sluttkontroll: users33/items81/loans0/messages0/feedback0/community_posts14/community_replies1/community_offers1/community_reports1/community_moderation2; PRAGMA foreign_key_check tom. Gammel lokal DB118784 byte, uendret fra11.10 kl21.00.29; offentlig vert ikke brukt. Eide preview-servere avsluttet, viewport tilbakestilt og testfane lukket; ingen runtime slettet. Screenshots i overordnet output: TrollaDel-nabolaget-20261013.jpg (Trolla/Naboprat), TrollaDel-privat-demosvar-20261013.jpg og TrollaDel-moderering-20261013.jpg. Skjermbevis viser ekte interne testtilstander, ikke virkelig brukeraktivitet.

Status: lokal kode og dokumentasjon, ikke commit/push/publisering/innlevering. Videre planlagt finpuss er separat fra disse faktisk utførte kontrollene; se PROCESS_LOG. Ingen garanti for ekte identiteter, tilbud, tjenester, modereringsbemanning, personvernrettigheter eller betaling.

## Markedsplassforbedring 13 oktober 2026

**Endelig samlet suite etter siste retting: 164 bestått på 416,44 s, exit0.** Kjørt med `.venv/Scripts/python.exe -m pytest -q --basetemp instance/pytest-marketplace-final`. Ingen appkode endret etterpå. Ny tests/test_marketplace.py har 33 tilfeller: alle seks lånetilstander; inklusiv datogrense/sammedag/neste dag; ugyldig, manglende og tidligere dato; blokkering ved forsinket henting og frigivelse etter eierbekreftet retur; periodepris i øre og datoer til detaljer; booking som blir utdatert mellom søk og beslutning; kontoseparasjon/idempotens/forfalsket bruker-ID; CSRF/GET/manglende gjenstand; avvisning av ekstern/ugyldig returadresse; additiv reinitialisering uten radendringer; filtre/tomt treff/escaping og vanlige HTML-skjemaer. Dette erstatter ikke eksisterende samtidighetstester, som også inngår i full suite.

Faktiske tidligere kjøringer i denne økten: discovery/inbox + pricing: 42 pass/1 feil på 59,71 s (korttekstens «per dag» rettet). Nye marketplace-tester: 32 pass/1 feil på 71,03 s (testfixture eksplisitt satt til Verktøy). Etter retting: marketplace + pricing **53 pass på 95,45 s**. Første fulle kjøring **162 pass/2 feil på 416,48 s**, med fixture-testmodulen innlastet før rettingen og gammel tom-katalogtekst. Tom katalog ble rettet før den endelige beståtte kjøringen ovenfor.

Python compileall, `node --check trolladel/static/discovery.js`, `pip check` bestod. Git diff --check bestod for sporede filer med eksisterende LF/CRLF-advarsler; nye filer var ikke inkludert i den kontrollen.

Browser i separat syntetisk runtime: innlogging, favoritt lagret/gjenfunnet, datosøk med 3 riktige treff og 2-dagers priser160/300/220 kr; detaljsjekk300 kr og begge forespørselsdatoer utfylt; kartmarkørens URL beholdt periode. Ingen lån, meldinger, feedback eller betaling sendt. Én favoritt er kun en intern testregistrering. Ingen error/warning i kontrollerte browser-devlogs. Ved bredder1280/390/320: dokument1265/375/305, ingen horisontalt overløp; 4/2/2 katalogkolonner. Innlogget nav ved390 har seks valg, hvert44 px høyt. Tastatur Tab fra søk til område ga synlig fokus. Ingen ekstern brukertest, skjermlesertest, belastningstest eller produksjonssikkerhetsrevisjon.

Skjermbevis i overordnet output/: `TrollaDel-forside-20261013.jpg` og `TrollaDel-datosok-favoritter-20261013.jpg`. Den første er desktop-viewport; den andre er ekte fullpage av det filtrerte tre-treff-søket, ikke en sammensatt mockup. Begge er oppdatert etter siste omstart i egen syntetisk runtime; innlogging, datosøk/priser og én intern favoritt ble kontrollert igjen. Eide preview-servere stoppet og port5173 uten lytter; browserviewport tilbakestilt og egen fungerende testfane lukket. Testdata er bevart. Tidligere lokal database og publisert database er ikke brukt som testdata eller endret; lokal fil beholder størrelse118784 og endringstid11.10 kl21.00.29. Ingen commit, push, publisering eller innlevering i denne runden.

10. oktober 2026. Windows, Python 3.12.14, Flask 3.1.2, Pillow 11.3.0, pytest 8.4.2 og tzdata 2025.2. Ingen påstand om brukertest med eksterne deltakere.

## Automatiserte tester

Kjørt fra prosjektmappen:

```text
.venv/Scripts/python.exe -m pytest -q --tb=short
39 passed in 110.60s (0:01:50)
```

| Regler | Utførte kontroller |
|---|---|
| R01 | Feil passord, riktig innlogging, utlogging, uautentisert mutasjon, manglende CSRF, byttet CSRF ved innlogging og responsoverskrifter |
| R02 | Bare eieren kan endre; forfalsket owner_id ignoreres; andre brukere får avslag |
| R03 | Påkrevde felt og bilde; tekst beholdes ved feil; ingen delvis oppføring |
| R04 | Ugyldige, passerte og reverserte datoer; kanoniske kalenderdatoer; samme dag; selv-lån avvises |
| R05 | Eier alene beslutter; dato kontrolleres på nytt ved godkjenning |
| R06 | Parallelle separate SQLite-forbindelser prøver like, indre, berørende og omsluttende perioder; akkurat én godkjenning og én hendelse. Neste dag lykkes; ventende forespørsler reserverer ikke |
| R07 | Begge deltakere kan avlyse før henting; reservasjon frigis; utenforstående og avlysning etter henting avvises |
| R08 | Hel reise; bare eier henter/bekrefter; låntaker rapporterer; henting utenfor periode avvises; passert hentefrist vises |
| R09 | Kontrollert klokke, forsinket lån, fortsatt synlig framtidig avtale, blokkert godkjenning/henting og frigivelse etter retur |
| R10 | HTML/JSON for begge deltakere i alle seks tilstander; kontakt bare i tre tillatte tilstander; endret ID, utenforstående og utlogget bruker; ingen kontakt i katalog/detalj |
| R11 | JPEG/PNG, feil innhold, SVG, farlig filnavn, for stor fil, generert navn, fjernet PNG/EXIF-metadata; feil ved DB-lagring rydder opplasting |
| R12 | Gjentatt godkjenning, henting, returmelding og bekreftelse gir ingen ekstra hendelser |

Ekstra kontroller: idempotent initialisering bevarer eksisterende data, tom katalog har forklaring og Europe/Oslo blir riktig ved midnatt. Den første kjøringen traff en testmiljøfeil i midlertidige mapper; løsningen og faktisk vellykket kjøring er beskrevet i PROCESS_LOG.

Etter siste gjennomgang av CSRF, bildelagring og initialisering ble de berørte testene kjørt på nytt:

```text
.venv/Scripts/python.exe -m pytest -q --tb=short -k 'r01 or r11 or initialization' --basetemp=instance/pytest-focused
10 passed, 29 deselected in 24.39s
```

## Oppstart og rent miljø

Et separat `instance/clean-venv` ble opprettet med venv og `pip install -r requirements.txt` lyktes, inkludert alle avhengigheter. I dette nye miljøet ble en separat, ny database under `instance/clean-start` opprettet automatisk. Katalog, gjenstand og innlogging ga HTTP 200 med Flask-testklienten.

Det samme rene miljøet kjørte hele testpakken:

```text
instance/clean-venv/Scripts/python.exe -m pytest -q --basetemp=instance/pytest-clean --tb=short
39 passed in 114.01s (0:01:54)
```

`pip check` i det opprinnelige miljøet: `No broken requirements found.` `git diff --check` ga ingen whitespacefeil. `instance/` er ignorert; runtime-database, sesjonshemmelighet, bilder og testmiljøer er ikke levert som kildekode. Dokumentasjon/BMAD-filer fra tidligere arbeid er bevart.

## Browser verification by the main agent

On 10 October 2026, the local server at `127.0.0.1:5173` was exercised through the in-app browser, not just the Flask test client:

- The catalogue, item detail and fictional sign-in pages loaded. Bjorn requested the seed drill for the same day, 10 October. No contact data appeared while REQUESTED.
- Astrid approved loan #1 and registered collection. Participant contact then appeared. Bjorn reported return; the loan remained COLLECTED until Astrid confirmed it. The resulting state was RETURNED with no transition buttons.
- A wording defect was observed: the historical borrower-report notice still said collection continued after the confirmed return. After the correction, the server was restarted and the same loan page was revisited. It now states that the owner confirmed return and the loan is closed, without the contradictory waiting notice or transition buttons.
- Astrid created a second fictional item using the existing generated drill illustration through the browser upload control. The saved detail displayed the title, description, area, condition and image. No real neighbour or actual loan data was used.
- Celine opened the observed URL `/loans/1` and received the same unavailable/not-found page, without participant data or contact.
- At a 390 by 844 viewport, the item, edit form, loan list and returned-loan detail were readable. Measured document scroll width was 375 pixels versus a 390-pixel viewport on the checked pages. Tab moved from title to description to condition, with a visible approximately 3-pixel brown focus outline. The temporary viewport override was reset.
- After the wrapping correction, item #2 was temporarily edited through the browser to use uninterrupted title/area values of 120 characters and a 200-character condition. Both its detail and catalogue wrapped without horizontal overflow at 390 pixels (document width 375). Its original fictional text was restored through the edit form, and the viewport override was reset again.

The browser journey is engineering QA, not a usability study with recruited participants. No public deployment, external participant study or macOS/Linux execution has taken place. Final review-patch verification is recorded separately below.

## Final expanded verification after review

The original implementation agent ran the focused new/affected checks: 25 passed, 28 deselected in 30.53s. Those deselections only apply to that focused command. The main agent then ran the entire expanded suite in both environments:

```text
.venv/Scripts/python.exe -m pytest -q --tb=short --basetemp=instance/pytest-review-final
53 passed in 77.58s (0:01:17)

instance/clean-venv/Scripts/python.exe -m pytest -q --tb=short --basetemp=instance/pytest-clean-final
53 passed in 77.60s (0:01:17)
```

Neither full run skipped or deselected any case. Added coverage verifies the actual rendered action destinations and CSRF fields, terminal return wording, populated participant loan groups, missed/blocked explanations, current image delivery and replacement, oriented JPEG pixels, stale-image text edits, nonexistent item zero, preserved 405 Allow headers, the actual production `today()` branch and image-limit/save-failure cleanup. All ten specification matrix rows are exercised: full journey, authentication, ownership, dates, concurrent decisions, cancellation, overdue, privacy, upload and repeated transitions.

Final main-agent checks: the exact README `flask --app trolladel init-db` command returned success while preserving data; `pip check` reported no broken requirements; Python compilation and tracked whitespace checks succeeded. Runtime files and secrets remain ignored. The preview server was used only on loopback and is stopped at handover. No commit, push, publishing or coursework submission was performed.

## Local-demo limitations confirmed during review

Server-side form-value retention applies to parsed validation errors. A request envelope above 6 MiB is rejected before form parsing and shows a generic error; use Back to recover the browser form and choose an image at or below 5 MiB. Concurrent first-start processes, deliberately enormous numeric record URLs and lock waits across exact midnight need additional hardening before public/multiprocess deployment. This build is loopback-only with fictional accounts, not production-ready.

## Rental-pricing extension — 11 October 2026

First focused run: 14 passed, 1 failed, 5 setup errors. SQLite rejected new columns after a table constraint. After correcting column order, the full existing-environment run and clean-environment focused run completed:

```text
.venv/Scripts/python.exe -m pytest -q --basetemp=instance/pytest-pricing-full --tb=short
73 passed in 163.60s (0:02:43)

instance/clean-venv/Scripts/python.exe -m pytest -q tests/test_pricing.py --basetemp=instance/pytest-clean-pricing --tb=short
20 passed in 19.87s
```

Neither command skipped or deselected cases. Only the new pricing module was run in the clean environment today; the older 53-test clean run above is historical. Coverage: integer-øre conversion; comma/dot and two decimals; invalid/negative/zero/non-finite/exponent/oversized prices; free/paid listing creation and edits; single-day and inclusive three-day totals; preview creates no request; unconfirmed or stale dates/rates require reconfirmation; submitted totals cannot override server calculation; frozen rate through approval/collection/return; cancellation; outsider denial; old free loans remain free; additive old-schema migration preserves IDs, users, items, loans and events through repeat initialization. Existing date/concurrency/auth/upload tests all passed in the full run.

Browser QA on the restarted local server: catalogue and form display free/rental choices. Created fictional item #4 at 50.25 NOK/day using the existing generated drill image, without altering older listings. As Bjorn, dates 11–13 October displayed three days and 150.75 NOK before confirmation. Sending produced loan #4 with the same stored rate/total, REQUESTED and no private contact. The rendered cancellation button produced CANCELLED. No money was moved or registered. A fresh preview, not a second request, was left open for demonstration. On a temporary narrow viewport, measured document scroll width 312 px was below actual inner width 325 px on the detail and quote pages (requested override 390×844); the viewport was reset. Screenshot `TrollaDel-leiepris.jpg` is stored in the task visualization directory.

`pip check`: no broken requirements. `compileall` exit 0. `git diff --check` exit 0 with existing line-ending warnings only. Main-agent direct code review checked price snapshot/transacting, migration defaults, unchanged access rules, template wording and test assertions. No independent subagent review, recruited participant test, public deployment or payment integration was performed in this extension. Local server remains running for the user's ongoing preview.

## Discovery, maps and conversations — 11 October 2026

```text
.venv/Scripts/python.exe -m pytest -q tests/test_pricing.py --basetemp=instance/pytest-discovery-smoke --tb=short
20 passed in 19.91s

.venv/Scripts/python.exe -m pytest -q --basetemp=instance/pytest-discovery-full --tb=short
96 passed in 198.71s (0:03:18)

instance/clean-venv/Scripts/python.exe -m pytest -q tests/test_discovery_inbox.py --basetemp=instance/pytest-clean-discovery --tb=short
23 passed in 35.66s
```

No skipped/deselected cases. The clean-environment command covers only the 23 new cases; no full clean rerun is claimed. Added checks exercise combined title/area/category/free/rental/price filters, ordering, empty results, malformed filters, agreement between list and map payload, grouped coordinates, finite/bounded/coarse location validation, repeat migration with retained data, participant-only thread access, forged sender ignored, CSRF, message length/escaping, unrelated-user denial, unread message/status-event counts, explicit read marking and messages not changing loan state. All 73 prior cases also pass in the complete run. Python compilation, pip check and tracked whitespace checks passed; existing LF/CRLF warnings only.

Browser QA on the restarted loopback server: searching drill with rental mode and a 60 NOK/day ceiling returned only the 50.25 NOK demo. Bjorn sent an explicitly fictional message in the already cancelled demo loan #4; Astrid saw it and the unread indicator. Marking that thread read reduced her total unread count from 8 to 5 (the other historical threads were not marked read). Message sending did not revive or change the cancelled loan.

As Astrid, the assistant added category tools and the fictional coarse point 63.4,10.3 to its own previously created rental demo #4 through the form/map-center button; no older user listing was categorized or located automatically. Opening the catalogue map displayed one group, a clickable count and a popup linking the priced item. Actual OpenStreetMap image tiles loaded; five inspected visible tile elements were complete, had nonzero natural size and referrerPolicy origin. Browser error/warning log was empty at the checked moment. Attribution was visible. The map does not load tiles while closed, has no prefetch/offline feature and does not send listing text or messages to the provider.

Responsive QA requested 1280×900 and 390×844 overrides; actual DOM widths were 1066 and 325 px respectively, with document scroll widths 1054 and 312 (no horizontal overflow). A locator click failed immediately after resizing; fresh AX state and a re-derived locator succeeded. Override was reset. Saved screenshots: `TrollaDel-sok-kart.jpg` and `TrollaDel-meldinger.jpg` in the task visualization folder. User-owned browser tab remains on the updated catalogue as Astrid; the local server remains running.

Main-agent direct review inspected access restrictions, message read transactions, HTML escaping, filter validation, coarse-coordinate persistence and map data disclosure. No independent agent review or external usability study was performed. Map panning around all of Norway, tile-outage behavior and high-volume operation were not exhaustively browser-tested; the fallback exists but no outage was simulated. This remains a local fictional demo, not a nationwide production service or payment service.

## Logout menu alignment — 11 October 2026

CSS-only correction: override the generic content-form button margin in navigation, align the navigation form/links, and reduce narrow-screen menu text/gaps while retaining wrapping. Browser reload and visual inspection confirmed all five menu choices, including Logg ut, share a row at the default actual 451 px viewport. DOM vertical centers were all 173.56 px and logout margin-top was 0 px. A temporary 1280×900 override produced actual width 1066 px; all five centers were 90.38 px, document scroll width 1054 px. Override reset afterward. Saved proof: `TrollaDel-meny-rettet.jpg` in the visualization directory. No logout POST was sent and no user data changed. No new automated application test run; the 96-test result above belongs to the earlier feature session.

Follow-up after user feedback: the button still used auto underline-offset and 5 px padding while links used 4 px and 0. CSS now matches those properties and hover decoration. Reload at actual 451 px plus screenshot confirmed the result. Measuring each label's text node separately (excluding the unread badge) gave identical text top 163.23 px and height 20 px, font 600 15 px / 24 px, padding 0 and underline-offset 4 px on all five controls. Saved `TrollaDel-meny-lik-stil.jpg`. No logout action, new wide-screen check or automated functional run in this follow-up.

## Explicit 30-person / 80-item demo expansion — 11 October 2026

Initial focused run: 5 failed in 8.11 s because the manifest had 82 rather than 80 items. The pre-import guard prevented writes. After correcting the manifest and exclusive image ownership handling: 5 passed in 65.91 s. Final focused run after the fixed catalogue-order permutation:

```text
.venv/Scripts/python.exe -m pytest -q tests/test_demo_data.py --basetemp=instance/pytest-demo-expansion-final --tb=short
5 passed in 67.14s (0:01:07)
```

Coverage: exact unique manifest counts; all six categories and free/rental prices; 30 distinct owners; all 80 image files decode as 800×520 PNG; contacts under example.invalid; fictional marking; 12 grouped coarse areas; additive preservation; hashed password verification; repeat import adds nothing; foreign keys; searchable guitar and rental car; current image route; username conflict rolls back without altering the existing account; simulated render failure rolls back and removes only own new files; an existing image is not overwritten or removed. Test databases only. No full application suite rerun or clean-environment rerun in this session. Compilation and git whitespace checks exit 0 (prior line-ending warnings only).

Local live-demo audit: consistent SQLite backup before import. Users 3→33; items 4→84; loans remained 4, events 14, messages 1, event_reads 2. All complete pre-existing rows compared against post-import rows and preserved. Foreign-key check empty. Import result (30,80), repeat (0,0). All 30 new usernames authenticated via a separate Flask test client; browser cookies unchanged.

Browser reload: 84 catalogue cards, 84 loaded images and 12 map-data groups. UI search guitar + Trolla returned Akustisk gitar owned by Ada Eksempel (fiktiv), free. Catalogue restored as Astrid. Screenshot `TrollaDel-84-gjenstander.jpg` saved in the visualization directory. No map-tile loading, new loans, messages, payments or public deployment in this verification. Illustrations are original labelled category cards, not product photographs or claims of real availability.

## Notification badge styling — 11 October 2026

Base template separates the message label from the count; the parent link has no decoration, only the label is underlined. Warm copper-orange badge and matching unread-thread accent; access/read logic unchanged.

```text
.venv/Scripts/python.exe -m pytest -q tests/test_discovery_inbox.py --basetemp=instance/pytest-notification-style --tb=short
23 passed in 35.12s
```

No full-suite rerun. git whitespace check passed with prior line-ending warnings. First color #b8632d / #fffaf2 computed 4.16:1 contrast, so final background #ad5928 / #fffaf2 computes 4.77:1 via sRGB relative luminance. Not a full accessibility audit. Local server restarted (same persistent DB/session secret, debug disabled) to reload the changed template. Browser confirmed link decoration none, label underline, badge none and rgb(173,89,40); unchanged count 5 and aria-label '5 uleste oppdateringer'. Actual inner width 451 px, scroll width 439 px. Screenshot `TrollaDel-varsel-kobber.jpg` saved in the visualization directory. No message/read/loan mutations, deployment or public exposure.
## Feedback and isolated hosted-demo preparation — 11 October 2026

- First focused run: 1 failed / 13 passed (17.50s). Untrusted host correctly rejected by Werkzeug but inherited template error handler tried to use missing URL adapter. Fixed SecurityError response.
- Corrected focused run: 14 passed (15.80s).
- Full-suite process, started before final cookie fix, collected 116 tests: **116 passed in 282.69s**. Do not interpret as a full rerun after the cookie fix.
- After final cookie fix and new package/cookie regressions: `pytest tests/test_feedback.py tests/test_public_demo.py -q --basetemp=instance/pytest-feedback-final --tb=short`: **16 passed in 19.24s**.

Coverage: anonymous feedback, private persistence, additive migration, rating/length/empty validation, CSRF/form-token check, escaped invalid form text, repeated-submit idempotency, persisted per-visitor rate limit; separate hosted database/images/secret/cookie, Secure cookie, exact trusted host, noindex, reject local instance reuse; archive excludes runtime data and includes Leaflet license; read-only image responses do not refresh permanent old-session cookies. Not a production security or load audit. New cookies bypass the simple visitor limit.

Browser: first POST exposed session overwrite risk during overlapping catalogue image responses. After SESSION_REFRESH_EACH_REQUEST=False and own server restart, POST displayed saved confirmation; returned to blank GET form. Width 451 / scroll width 436. One explicit internal-test row retained locally; no user feedback discarded. Screenshots `TrollaDel-tilbakemelding.jpg` and `TrollaDel-tilbakemelding-lagret.jpg` in visualization directory. Existing local counts users33/items84/loans4/events14/messages1/event_reads2 preserved; feedback1; foreign keys valid.

Hosting smoke test: real public_demo CLI with reserved example hostname and separate ignored local data directory added 30 users / 80 items, repeat 0/0. WSGI import returns HTTPS test-client 200 and noindex; isolated totals users33/items81/loans0/messages0/feedback0. Source ZIP: 32 files, 88165 bytes, no instance/.git/sources. No live external deployment test: provider account awaits user's email confirmation. No live URL, commit, push, payment, or school submission.

## Actual PythonAnywhere EU deployment — 11 October 2026

Live URL: https://naudeer.eu.pythonanywhere.com/. Manual configuration/Python3.12, own virtualenv and independent runtime DB/images/secret. Only /static/ mapped to code static directory; Force HTTPS enabled. Email confirmation succeeded using the newest legitimate Gmail confirmation link after explicit user authorization. No real password/token/contact saved in project logs.

Actual upload: 32 files/88165 bytes; local and remote ZIP SHA256 both `9a85a5af435dc586ae64e087cb7e1a7b8a640cebf021b696775a891584eca6cb`. Server-side read-only comparison of every extracted source file against the ZIP: `source_files 32 all_match True`. This identifies the deployed source snapshot, not a Git commit. Later local documentation edits were not uploaded again.

Provider install succeeded: Flask3.1.2, Pillow11.3.0, tzdata2025.2; transitive packages blinker1.9.0/click8.5.0/itsdangerous2.2.0/Jinja2 3.1.6/MarkupSafe3.0.4/Werkzeug3.1.9. Seed CLI reported30 new persons/80 items, total33/81. First WSGI load failed with SQLite database-is-locked while seed import held its transaction; completed seed then reload resolved it. No schema/data reset, DB deletion or permission weakening.

Live browser checks through HTTPS:

- Anonymous catalogue81 results, images81 and loaded81; viewport1280/document1265, no horizontal overflow at that width.
- Fictitious bjorn login retained session; starterdrill request for11.10.2026 created loan1.
- One explicitly marked internal message saved/displayed; astrid login showed2 unread updates.
- Owner approved loan, registered pickup, confirmed return: final state Tilbakelevert. No actual loan/payment.
- One explicitly marked internal feedback submitted; thanks page confirmed saved, not visible to other testers.
- Logout succeeded; visiting http://naudeer.eu.pythonanywhere.com/ redirected to actual HTTPS address with working anonymous catalogue.
- Remote SQLite read-only counts users33/items81/loans1/messages1/feedback1; foreign_key_check empty. Internal records retained, not reported as real user feedback.

Remote WSGI HTTPS test-client (not proxy/transport-header capture): /login200; cookie header contains all Secure/HttpOnly/SameSite=Lax flags; X-Robots-Tag noindex,nofollow,noarchive. /instance/shared-demo/trolladel.sqlite, /feedback/list and /feedback/1 returned404. Private feedback has no read/list route in source. These spot checks do not establish comprehensive production security or exclusive link-recipient access. Demo identities are shared, URL can be forwarded/discovered, noindex is not a gate.

Screenshots saved: TrollaDel-publisert-20261011.png (anonymous hosted front page), TrollaDel-hostet-feedback-20261011.png (actual saved feedback confirmation). No new full pytest run or app-code changes this session; earlier116/16 results retain their stated timing/scope. Documentation whitespace check follows. Provider control panel first expiry11.11.2026; monthly renewal required. No paid plan, custom-domain purchase, GitHub push, commit or school submission. Existing local data/server untouched.

## Galleri og norske tegn 11 oktober 2026

Nye tests/test_gallery.py: 14 tester bestod på 31,58 s. De dekker 1/3/6 bilder, alle bilder tilgjengelige gjennom den kontrollerte bildestien, UTF-8 i tittel/beskrivelse/område/filnavn, norsk casefold-søk og redigering uten bildeforringelse. Videre: legg til eller erstatt, gamle filer bevart men ikke lenger offentlig servert, reinitialisering uten datatap, 7 bilder/for mange samlet/ugyldig andre bilde/for stort andre bilde/tom erstatning uten delvis lagring, eierkontroll, serverfeil med bevart tekst over gammel 6-MiB-totalgrense, distinkte norske fontglyfer, idempotent reparasjon med vern av endret tittel/bildefil og fontlisens i kildepakken.

Eksisterende journey/feedback-filer: 61 bestått på 175,77 s. Samlet suite: **131 bestått på 358,78 s**. Hele kjøringen startet før siste lille avgrensning av error-malens gjenopprettingslenke til HTTP400/413. Etter den endringen bestod gallery/public-demo-filene med **22 tester på 38,96 s**. Python compileall og Node JavaScript-syntakskontroll ga exit0. Dette er ikke en belastningstest eller full sikkerhetsrevisjon.

Lokal browserverifikasjon: Tre filer valgt gjennom faktisk filvelger (multiple=true), tydelig intern testgjenstand lagret som id85 med æøåÆØÅ, tittel/beskrivelse/område beholdt. For stor fil (5 MiB+1 byte) viste inline feil og to handlingsknapper før sending. Tilbake til opplysningene fokuserte tittelfeltet. Reload gjenopprettet tekst og krevde nytt bildevalg; deretter lagring og bildebytte til bilde2 av3. Nytt skjema var blankt etter lagringsbekreftelsen. Ingen JS warning/error i denne testfanen. Ved måling: viewport1280, dokumentbredde1265, to kolonner516px, ingen horisontalt overløp. Ingen mobilbredde ble testet i denne økten.

Lokal demoreparasjon: konsistent backup instance/backups/gallery-20261011-210027.sqlite; 80 kjente syntetiske kort fikk nye v2-bildepekere, gjentakelse0 og foreign_key_check tom. De gamle kortfilene er bevart. Skrifttypen DejaVuSans.ttf og uendret LICENSE.txt er hentet fra Matplotlibs offisielle v3.10.7-kilde, ikke fra Windows sin proprietære fonts-mappe.

Kildepakke: instance/TrollaDel-hosting-20261011-gallery.zip; 35 filer; 474354 byte; SHA256 d4057b3bcf0bd56518b105fff4c3e9c685cdb0ebc2dc508d22345e1cb8914736. Allowlist under trolladel/ og deploy/, med font og lisens; ingen runtime-data, privat feedback, uploads, nøkkel, .git, sources eller testdatabase. Uploadsize og hash bekreftet på PythonAnywhere EU, alle35 utpakkede filer byte-like pakken. Privat konsistent vertsbackup før oppdateringen: /home/Naudeer/trolladel-backups/gallery-20261011-185829/before.sqlite og files.zip med115 filer. Førverdier users33/items82/loans3/events7/messages1/feedback2. Offentlig sluttkontroll dokumenteres separat etter oppstart.

### Offentlig sluttkontroll 12 oktober 2026

80 opprinnelige demokort reparert til v2, gjentakelse0. Før browser-skrivetesten: full rad-sammenligning mot backup identisk for users, loans, events, messages, feedback og items uten cover-feltet. Eksisterende brukeroppføring82 er beholdt. Utløpt browserøkt etter opphold ga401; fiktiv Astrid-innlogging lyktes, skjemautkastet ble gjenopprettet. Ingen endring i ekte legitimasjon.

På faktisk HTTPS-nettside: for stor fil ga inline feil og to knapper; norsk tittel/beskrivelse/område beholdt. Tre bilder valgt i filvelgeren og lagret som merket intern oppføring83. Galleri viste bilde3 av3 etter klikk, alle fire img-elementer (hovedbilde og miniatyrer) complete/naturalWidth>0. Viewport1280/dokument1265, ingen horisontalt overløp. Devlogs ga ingen warning/error. Norsk søk Høytrykkspyler ga ett treff (id68); visuelt kontrollert ø i selve kortbildet og Rengjøring. Ingen ny lånetest, melding eller feedback-innsending.

Slutt-DB, read-only kontroll: users33/items83/loans3/events7/messages1/feedback2/item_images2, DEMO_V2=80, foreign_key_check tom. Oppføring83 er den eneste nye raden som denne publiserte galleritesten tilføyde. Skjermbilder i visualiseringsmappen: TrollaDel-stor-fil-rettet-20261012.png og TrollaDel-galleri-20261012.png. Appen er publisert på samme URL; ikke committed/pushet/innlevert.
