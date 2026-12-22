# Tidsrekkeprosjekt: norske strømpriser

Bruk statsmodels til AR/MA/ARMA/ARIMA og VAR, og utvikle analyse, databehandling og evaluering steg for steg.

Malen inneholder fungerende hjelpefunksjoner og en syntetisk demo. Den inneholder
ikke ferdig datainnhenting, modellvalg, valideringsresultater eller sluttanalyse.

## 1. Åpne i VS Code

Pakk ut ZIP-filen. Velg **File > Open Folder** og åpne `tidsrekkeprosjekt`, altså
mappen som inneholder denne README-en, `src` og `requirements.txt`.
Installer VS Code-utvidelsene **Python** og **Jupyter** fra Microsoft.

## 2. Opprett et virtuelt miljø

Bruk Python 3.11 eller nyere. Kjør fra prosjektroten i VS Code-terminalen.

Windows:
```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m src.main --demo
```

macOS/Linux:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m src.main --demo
```

Disse kommandoene virker uten å aktivere miljøet. Det unngår problemer med
PowerShells regler for kjøring av aktiveringsskript.

Velg deretter **Ctrl+Shift+P > Python: Select Interpreter** og Python fra `.venv`.
Velg det samme miljøet som kernel via **Select Kernel** i hver notebook [1].
Når dette er satt, kan du kjøre `python -m src.main --demo` i en ny terminal som
bruker miljøet. Bruk de eksplisitte Python-stiene over hvis du er usikker.

## 3. Hva ligger hvor?

| Mappe/fil | Ansvar |
|---|---|
| `data/raw/` | Uendrede JSON-responser fra datakilden |
| `data/processed/` | Kontrollerte døgnpriser, klare til analyse |
| `notebooks/01_datautforskning.ipynb` | Plott, datakvalitet, ACF/PACF og stasjonaritet |
| `notebooks/02_modeller.ipynb` | ARIMA/VAR, parameterestimater og AIC/BIC |
| `notebooks/03_evaluering.ipynb` | Validering og rullerende prognoser |
| `src/config.py` | Stier, prisområder, horisonter og datodeling |
| `src/data.py` | CSV-lesing, datokontroll og datodeling |
| `src/models.py` | Små funksjoner rundt statsmodels [2,3] |
| `src/features.py` | Historiske forklaringsvariabler for senere ML-del |
| `src/evaluation.py` | Referansemodell, MAE/RMSE og evalueringssløyfe |
| `src/plots.py` | ACF/PACF-figurer |
| `src/main.py` | En enkel kjørbar inngang til prosjektet |
| `outputs/` | Genererte figurer, tabeller og eventuelle modeller |
| `reports/resultater.md` | Kort rapport du fyller ut underveis |
| `.vscode/` | Anbefalte utvidelser og kjøreoppsett |

Bruk notebooks til å tenke og utforske. Flytt kode til `src` når du bruker den
flere steder. Ikke lag et stort rammeverk før du trenger det.

## 4. Begynn her

1. Kjør demoen og kontroller at du får `demo_acf_pacf.png` i `outputs/figures/`.
2. Åpne notebook 01. Den bruker tydelig merkede syntetiske data hvis egen CSV mangler.
3. Hent først én uke strømpriser i NO3. Utvikle innhentingen i `src/data.py`.
4. Lag døgnsnitt etter reglene i `data/README.md`, og hent deretter flere områder/år.
5. Lag `data/processed/daily_prices.csv`. Juster datoene i `src/config.py` ved behov.
6. Utforsk kun treningsdata. Vurder stasjonaritet før ARMA og standard VAR.
7. Bruk notebook 02 til kandidater og notebook 03 til sammenligning på validering.
8. Frys valgene før slutt-test. Fyll ut rapporten og README med faktiske resultater.

## 5. Modeller og evaluering

`fit_arima(y_train, order=(p,d,q))` håndterer AR, MA, ARMA og ARIMA gjennom
statsmodels [2]. AIC/BIC ligger i resultatobjektet. `fit_var(Y_train, lags=2)`
forventer en flerkolonnetabell med serier som er passende behandlet for stasjonaritet [3].

`rolling_forecast` er en grunnsløyfe for én responsserie. Bruk den med ARIMA eller
referansemodellen. Den passer ikke direkte til VAR eller læringsmodeller ennå:
utvid den til å gi historikk for alle områder, men lagre og score samme NO3-mål.
Evaluer hver horisont separat. Funksjonen gjør ikke hyperparametersøk.
Ved nye treningsrader med mål `y(t+h)` må måldatoen være kjent på treningstidspunktet.

Bibliotekene håndterer estimeringen. Ditt arbeid er særlig datakontroll,
modellbegrunnelse, referanser, rettferdig evaluering og tolkning av resultatene.

## 6. Reproduserbarhet

Kjør alle kommandoer fra prosjektroten. Etter installasjon kan du fryse versjonene:
```bash
python -m pip freeze > requirements-lock.txt
```
Bruk Python fra `.venv` også her. Ikke ta med `.venv`, rådata eller store genererte
filer i Git; `.gitignore` er satt opp for dette. Ta vare på viktige resultattabeller
og figurer separat eller legg bevisst utvalgte små filer i Git når analysen er ferdig.

## Dokumentasjon

[1] https://code.visualstudio.com/docs/python/environments
[2] https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html
[3] https://www.statsmodels.org/stable/vector_ar.html
Datakilde: https://www.hvakosterstrommen.no/strompris-api
