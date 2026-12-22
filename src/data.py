"""Les ferdige dagsdata. Utvikle selve API-innhentingen her senere."""
import json
import time
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from .config import RAW_DIR, DAILY_DATA, AREAS, RANDOM_SEED


def load_daily_prices(path):
    """CSV-format: date,NO1,NO3,NO5. Priser i samme enhet, f.eks. EUR/kWh.

    Ikke hopp over manglende kalenderdager: det endrer betydningen av lag.
    Funksjonen fyller ikke hull automatisk.
    """
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
    if not isinstance(df.index, pd.DatetimeIndex) or df.index.hasnans:
        raise ValueError("Datokolonnen må inneholde gyldige datoer.")
    if df.index.tz is not None or not df.index.equals(df.index.normalize()):
        raise ValueError("Bruk lokale kalenderdatoer uten klokkeslett/tidssone i dagsfilen.")
    if df.index.has_duplicates:
        raise ValueError("Doble datoer i datasettet.")
    if missing := set(AREAS) - set(df.columns):
        raise ValueError(f"Mangler kolonner: {sorted(missing)}")
    df = df[AREAS].apply(pd.to_numeric, errors="raise")
    if len(df) < 40 or not np.isfinite(df.to_numpy()).all():
        raise ValueError("Trenger minst 40 dager med endelige, numeriske priser.")
    expected = pd.date_range(df.index.min(), df.index.max(), freq="D")
    if not df.index.equals(expected):
        raise ValueError("Manglende kalenderdager. Undersøk rådata før modellering.")
    return df.asfreq("D")


def split_by_date(df, train_end, validation_end):
    """Del etter kalenderdato; ingen tilfeldig stokking."""
    if pd.Timestamp(train_end) >= pd.Timestamp(validation_end):
        raise ValueError("Treningsslutt må være før valideringsslutt.")
    train = df.loc[:train_end].copy()
    validation = df.loc[(df.index > pd.Timestamp(train_end)) &
                        (df.index <= pd.Timestamp(validation_end))].copy()
    test = df.loc[df.index > pd.Timestamp(validation_end)].copy()
    if any(part.empty for part in (train, validation, test)):
        raise ValueError("En delperiode er tom. Endre datoene i src/config.py.")
    return train, validation, test


def make_demo_data(n=500, seed=RANDOM_SEED):
    """SYNTETISKE, stasjonære data kun for å teste at oppsettet fungerer."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(scale=0.01, size=(n, 3))
    values = np.zeros((n, 3))
    A = np.array([[0.6, 0.1, 0.0], [0.1, 0.5, 0.1], [0.0, 0.1, 0.5]])
    for t in range(1, n):
        values[t] = A @ values[t - 1] + noise[t]
    return pd.DataFrame(values, index=pd.date_range("2023-01-01", periods=n,
                        freq="D"), columns=AREAS).rename_axis("date")


def fetch_day(day, area, session):
    """Hent én dag, eller les en tidligere nedlastet kopi."""

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    filename = RAW_DIR / f"{day.isoformat()}_{area}.json"

    # Bruk lokal kopi hvis vi allerede har hentet denne dagen.
    if filename.exists():
        return json.loads(filename.read_text(encoding="utf-8"))

    url = (
        "https://www.hvakosterstrommen.no/api/v1/prices/"
        f"{day:%Y}/{day:%m-%d}_{area}.json"
    )

    response = session.get(url, timeout=30)
    response.raise_for_status()

    records = response.json()

    if not isinstance(records, list) or not records:
        raise ValueError(f"Tomt eller uventet svar for {day}, {area}")

    filename.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # En liten pause mellom nye forespørsler.
    time.sleep(0.2)
    return records


def calculate_daily_average(records, day):
    """Kontroller at hele døgnet er dekket, og beregn EUR/kWh."""

    df = pd.DataFrame(records)

    # UTC gjør at tidsforskjeller beregnes riktig også rundt sommertid.
    df["start"] = pd.to_datetime(df["time_start"], utc=True)
    df["end"] = pd.to_datetime(df["time_end"], utc=True)
    df["price"] = pd.to_numeric(df["EUR_per_kWh"], errors="raise")

    df = df.sort_values("start").reset_index(drop=True)

    # Starttidspunktet til neste prisintervall.
    next_start = df["start"].shift(-1)

    # Norske klokkeslett, inkludert riktig sommer-/vintertid.
    local_start = df["start"].dt.tz_convert("Europe/Oslo")
    local_next = next_start.dt.tz_convert("Europe/Oslo")

    # Samme lokale klokkeslett, men én faktisk time mellom startene.
    same_clock_time = (
        local_start.dt.tz_localize(None)
        == local_next.dt.tz_localize(None)
    )

    one_hour = pd.Timedelta(hours=1)

    # Avgrens korreksjonen til akkurat overlappsmønsteret vi fant.
    repair = (
        same_clock_time
        & ((next_start - df["start"]) == one_hour)
        & ((df["end"] - next_start) == one_hour)
    )

    if repair.any():
        print(f"Korrigerer {int(repair.sum())} vintertidsintervall for {day}")
        df.loc[repair, "end"] = next_start.loc[repair]

    if df[["start", "end"]].isna().any().any():
        raise ValueError(f"Ugyldige tidsstempler for {day}")

    if not np.isfinite(df["price"].to_numpy()).all():
        raise ValueError(f"Ugyldige priser for {day}")

    # Finn starten og slutten på dette norske kalenderdøgnet.
    day_start = pd.Timestamp(day).tz_localize("Europe/Oslo")
    day_end = pd.Timestamp(
        day + timedelta(days=1)
    ).tz_localize("Europe/Oslo")

    # Behold intervaller som starter innenfor dette kalenderdøgnet.
    belongs_to_day = (
        (df["start"] >= day_start)
        & (df["start"] < day_end)
    )

    removed = int((~belongs_to_day).sum())

    if removed:
        print(f"{day}: utelater {removed} intervall(er) utenfor døgnet")

    df = df.loc[belongs_to_day].copy().reset_index(drop=True)

    if df.empty:
        raise ValueError(f"Ingen intervaller innenfor døgnet for {day}")

    if df["start"].iloc[0] != day_start:
        raise ValueError(f"Begynnelsen av døgnet mangler for {day}")

    if df["end"].iloc[-1] != day_end:
        print("Antall intervaller:", len(df))

        print("\nSiste fem intervaller fra API-et:")
        print(df[["time_start", "time_end"]].tail(5).to_string(index=False))

        print("\nFaktisk slutt i UTC:", df["end"].iloc[-1])
        print("Forventet slutt i UTC:", day_end.tz_convert("UTC"))

        raise ValueError(f"Slutten av døgnet mangler for {day}")

    # Hvert intervall skal starte akkurat der det forrige sluttet.
    starts = df["start"].iloc[1:].to_numpy()
    previous_ends = df["end"].iloc[:-1].to_numpy()

    if not np.array_equal(starts, previous_ends):
        print(df[["time_start", "time_end"]].to_string(index=False))
        raise ValueError(f"Hull, overlapp eller duplikater for {day}")

    duration = (df["end"] - df["start"]).dt.total_seconds()

    if (duration <= 0).any():
        raise ValueError(f"Ugyldig intervallengde for {day}")
    "Regner her ut daglig average, hvor det også tas hensyn til evt forskjellige lengde på intervaller i datasettet"
    daily_average = (
        (df["price"] * duration).sum() / duration.sum()
    )

    return float(daily_average)

def download_daily_prices(start_date, end_date, output_path=DAILY_DATA):
    """Hent alle områdene og lagre én rad per kalenderdag."""

    dates = pd.date_range(start_date, end_date, freq="D")

    if dates.empty:
        raise ValueError("Startdato må være før eller lik sluttdato.")

    rows = []

    with requests.Session() as session:
        for timestamp in dates:
            day = timestamp.date()

            row = {"date": day.isoformat()}

            for area in AREAS:
                print(f"Behandler {day}, {area}")

                records = fetch_day(day, area, session)

                row[area] = calculate_daily_average(records, day)

            rows.append(row)

    daily_prices = pd.DataFrame(
        rows,
        columns=["date", *AREAS],
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Bytt ut målfilen først når hele perioden er ferdig behandlet.
    temporary_path = output_path.with_suffix(".tmp")
    daily_prices.to_csv(temporary_path, index=False)
    temporary_path.replace(output_path)

    print(f"Lagret {len(daily_prices)} dager til {output_path}")

    return daily_prices



if __name__ == "__main__":
    download_daily_prices(
        start_date="2022-01-01",
        end_date="2026-12-21",
    )