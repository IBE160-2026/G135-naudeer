# TrollaDel innleveringsklargjøring

## 2026-12-01 kl. 15:18 — nebb-naudeer

### Oppgave
Brukeren ba om å rette FINN-formuleringen i sin refleksjonsrapport, etterregistrere opplysningen om en prisfeil og deretter klargjøre og levere TrollaDel. Arbeidet er utført av KI-assistenten på brukerens bestilling.

### Plan
- Bevar den mottatte Word-filen, og rett én formulering i en egen kopi.
- Etterregistrer brukerens opplysninger uten å konstruere historiske datoer eller tester.
- Kontroller kodekopien, hent faktisk kursrepo og legg til testet kode uten å omskrive tidligere historikk.
- Kontroller riktig WISEflow-innlevering og formkrav før eventuell innsending.

### Resultat
Kode og dokumentasjon er lagt til i commit 5265618a9837c0684dc87d5d1b4575476b35d5b0. Tidligere kursrepo inneholdt ingen appkode. Alle 58 app-, test- og deploy-filer samsvarer byte for byte med utvalget som bestod 287 tester på 450,13 sekunder i en separat runtime. pip check og isolert oppstartskontroll er dokumentert i docs/TEST_RESULTS.md. Ingen ny testkjøring er påstått for rene tekst-/loggendringer.

Original Word-fil er uendret. En rettet rapportkopi ligger utenfor repoet; personlige refleksjoner lastes ikke opp hit. Opplysningen om prisfeilen er etterregistrert i docs/PROCESS_LOG.md som brukerens redegjørelse. Den er ikke gjenskapt som en ny verifisert feil eller kodeendring. Eksisterende .docs, .claude og Git-historikk er bevart. Ingen private driftsdata, nøkler eller opplastinger er kopiert inn. Offentlig PythonAnywhere er urørt. Første whitespace-kontroll fant en ekstra blanklinje i testloggen, som ble fjernet. To eksisterende avsluttende mellomrom i den uendrede tredjepartslisensen er bevart; øvrige filer bestod kontrollen med lisensfilen eksplisitt unntatt.

Ved loggføringen er WISEflow-levering ikke gjennomført. Den mottatte rapporten er innholdskontrollert. Automatisk dokumentrendering mangler LibreOffice, og forsøk på Word-kontroll har hittil møtt en feil i vindusstyringen. Innleveringsstedet som tidligere kunne leses var LOG255, ikke IBE160. Korrekt flow må derfor kontrolleres.

### Åpne punkter
- Kontroller gjeldende IBE160-rapportmal, riktig flow, leveranseformat og eventuelle omslagskrav før innsending.
- Kontroller rapportens faktiske sideoppsett/PDF og ta vare på kvittering før levering markeres som utført.
