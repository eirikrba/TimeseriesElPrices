"""Samle prosjektvalg her. Datoer er forslag du kan endre før analysen."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "outputs" / "figures"
TABLES_DIR = ROOT / "outputs" / "tables"
MODELS_DIR = ROOT / "outputs" / "models"
DAILY_DATA = PROCESSED_DIR / "daily_prices.csv"
AREAS = ["NO1", "NO3", "NO5"]
TARGET = "NO3"
TRAIN_END = "2024-12-31"
VALIDATION_END = "2025-12-31"
HORIZONS = (1, 7)
RANDOM_SEED = 42


def create_directories():
    for path in (RAW_DIR, PROCESSED_DIR, FIGURES_DIR, TABLES_DIR, MODELS_DIR):
        path.mkdir(parents=True, exist_ok=True)
