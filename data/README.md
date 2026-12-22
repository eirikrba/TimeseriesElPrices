# Dataformat og innhenting

Ingen virkelige strømpriser følger med. Demoen lager bare syntetiske data i minnet.

## raw/
Lagre uendrede JSON-responser fra API-et her, gjerne per dato og prisområde.
Start med én uke før du henter flere år. Bruk timeout, statuskontroll og lokal cache.
Datakilde: https://www.hvakosterstrommen.no/strompris-api

## processed/daily_prices.csv
Lag en fil med følgende kolonner:

- `date`: lokal kalenderdato i format YYYY-MM-DD, uten klokkeslett/tidssone.
- `NO1`, `NO3`, `NO5`: varighetsvektet døgnsnitt i samme enhet, f.eks. EUR/kWh.

Én rad per kalenderdag. Prisene kan være negative. Ikke log-transformer automatisk.

Beregn døgnsnitt fra pris × intervallvarighet delt på døgnets totale varighet.
Bruk kildens tidsstempler og Europe/Oslo ved aggregering. Håndter sommertid,
varierende intervallengde, duplikater og hull før modellering. Ikke anta 24 rader/døgn.
Dokumenter datakilde, enhet, henteperiode og regler i notebook 01.

## Informasjonstidspunkt
Forslag: prognose kl. 09 på dato t, med publiserte priser til og med prisdag t.
Priser for dag t er normalt kjent fra dagen før. Prediker dag t+1 og t+7.
Kontroller publiseringsreglene hos dataleverandøren, og dokumenter at historiske
API-filer ikke beviser hva som faktisk var tilgjengelig ved hvert prognosetidspunkt.

Innhenting og døgnaggregering er dine første utviklingsoppgaver, ikke ferdig kode i malen.
