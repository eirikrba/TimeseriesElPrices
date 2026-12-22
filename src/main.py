"""Kjør fra prosjektroten: python -m src.main --demo."""
import argparse
import matplotlib.pyplot as plt
from .config import (DAILY_DATA, FIGURES_DIR, TABLES_DIR, TARGET,
                     TRAIN_END, VALIDATION_END, create_directories)
from .data import load_daily_prices, make_demo_data, split_by_date
from .models import fit_arima
from .plots import plot_acf_pacf


def main():
    parser = argparse.ArgumentParser(description="Startpunkt for tidsrekkeprosjektet")
    parser.add_argument("--demo", action="store_true", help="Test med syntetiske data")
    args = parser.parse_args()
    create_directories()
    if args.demo:
        print("DEMO: Syntetiske data. Ingen resultater fra strømprosjektet.")
        train = make_demo_data().iloc[:350]
        prefix = "demo_"
    else:
        if not DAILY_DATA.exists():
            parser.error(f"Mangler {DAILY_DATA}. Se data/README.md eller kjør --demo.")
        data = load_daily_prices(DAILY_DATA)
        train, validation, test = split_by_date(data, TRAIN_END, VALIDATION_END)
        print(f"Trening: {len(train)}, validering: {len(validation)}, test: {len(test)} dager")
        prefix = "train_"
    fig = plot_acf_pacf(train[TARGET], title=f"{prefix}{TARGET}: treningsdata")
    fig.savefig(FIGURES_DIR / f"{prefix}acf_pacf.png", dpi=150)
    plt.close(fig)
    # Eksempelmodell; ikke et automatisk eller ferdig modellvalg.
    result = fit_arima(train[TARGET], order=(1, 0, 0))
    (TABLES_DIR / f"{prefix}ar1_summary.txt").write_text(result.summary().as_text(), encoding="utf-8")
    print(f"AR(1)-eksempel: AIC={result.aic:.2f}, BIC={result.bic:.2f}")
    print("Figur og modellsammendrag er lagret i outputs/.")
    print("Neste steg: utforsk stasjonaritet og sammenlign kandidater på valideringsperioden.")


if __name__ == "__main__":
    main()
