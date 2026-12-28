# Daily Electricity Price Forecasting in Norway

A notebook-based time-series project investigating daily average spot prices in **NO3 (Central Norway)**. The project compares classical forecasting models with simple benchmarks and examines whether a GARCH extension improves forecast uncertainty estimates.

Two questions guide the analysis:

1. Can AR, ARMA, ARIMA or VAR improve one-day-ahead price forecasts over the last observed price?
2. Can time-varying volatility improve prediction intervals around a fixed mean forecast?

## Main results

The final evaluation covers **355 days, from 1 January to 21 December 2026**. Specifications were selected using 2025 validation data and refitted on 2022–2025 before testing.

| Experiment | Test-period finding |
|---|---|
| Point forecasts | ARIMA(2,1,1) reduces MAE by **6.14%** and RMSE by **7.51%** relative to the last-observed-price benchmark. |
| Prediction intervals | GARCH(1,1), around the same ARMA(2,1) mean as its constant-variance reference, reduces mean interval score by **11.5%**. |

### Price forecasts

All errors below are in EUR/kWh. Lower MAE and RMSE are better.

| Model | MAE | RMSE |
|---|---:|---:|
| **ARIMA(2,1,1)** | **0.015794** | **0.022185** |
| Last observed price | 0.016828 | 0.023986 |
| Same weekday last week | 0.025836 | 0.036170 |

### Uncertainty forecasts

Both methods use nominal 95% intervals around an identical **ARMA(2,1)** point forecast.

| Variance method | Coverage | Mean width | Mean interval score |
|---|---:|---:|---:|
| Constant variance | 88.17% | 0.070973 | 0.148854 |
| **GARCH(1,1)** | **92.68%** | 0.088136 | **0.131697** |

GARCH increases average width by approximately **24.2%** while reducing penalties for missed observations enough to improve the overall interval score. Coverage nevertheless remains below 95%, and improvements are not uniform across months.

**These are separate experiments.** GARCH does not change the ARMA point forecast in this two-stage setup. Its intervals are not attached to the selected ARIMA forecast, and the project does not evaluate a jointly estimated ARIMA–GARCH model.

## Notebook guide

The notebooks contain the main explanations, figures and interpretations. Read or run them in this order:

| Notebook | Contents |
|---|---|
| [01 — Data exploration](notebooks/01_dataexploration.ipynb) | Data checks, price levels and changes, rolling summaries, extreme observations, calendar patterns, ACF/PACF, ADF/KPSS and relationships between areas. |
| [02 — Model development and validation](notebooks/02_modeller.ipynb) | Candidate fitting, residual diagnostics, VAR, two-stage GARCH, one-day validation and saved final model choices. |
| [03 — Final evaluation](notebooks/03_evaluering.ipynb) | Refit of selected specifications, sequential test forecasts, point accuracy, interval quality and project conclusions. |

## Data and forecast definition

Data are retrieved from the [Hva koster strømmen API](https://www.hvakosterstrommen.no/strompris-api), using the `EUR_per_kWh` field for NO1, NO3 and NO5. NO3 is the target; NO1 provides the additional series in the VAR comparison. The API documents that prices exclude VAT and electricity support has not been deducted.

The processed dataset contains **1,816 consecutive delivery dates**, from 2022-01-01 to 2026-12-21. Daily prices are duration-weighted averages of the source intervals. Timestamps are processed in UTC, while delivery-day boundaries use `Europe/Oslo` to accommodate daylight-saving transitions. Raw responses are cached by date and area. The processing checks coverage, gaps and overlaps and applies a narrowly defined autumn-overlap correction documented in notebook 01.

Prices are indexed by **delivery date**, not publication time. The intended forecast for delivery day D is issued on D−1 before publication of D's day-ahead prices, using published prices through delivery day D−1. Historical availability at that origin is an explicit assumption: the daily CSV does not record publication timestamps.

## Methodology

| Phase | Estimation data | Evaluation data |
|---|---|---|
| Training analysis | 2022–2024 | Training diagnostics |
| Validation | 2022–2024 | 2025 |
| Final test | Refit once on 2022–2025 | 2026-01-01–2026-12-21 |

The candidates are AR(1), ARMA(1,1), ARMA(2,1), ARIMA(2,1,1) and a two-area VAR. The training BIC rule selects VAR(3) in levels; its stationarity limitations are discussed in notebook 02. Benchmarks use the last observed price and the same weekday's price from the previous week.

The volatility extension fits a zero-mean Gaussian GARCH(1,1) to ARMA(2,1) training residuals. This is a two-stage plug-in procedure, with the mean coefficients held fixed.

Within validation and testing, coefficients remain fixed while histories, filter states and GARCH variances update daily. Each forecast is issued before its target observation is used. Models are compared on identical dates within each evaluation period.

Point forecasts use MAE, RMSE and mean error. Uncertainty forecasts use coverage, interval width and interval score, which penalises both excessive width and observations outside the interval. The final test assesses the frozen choices rather than selecting new models.

## Project files

| Path | Purpose |
|---|---|
| `notebooks/` | The three analysis notebooks |
| `src/config.py` | Paths, price areas and chronological split dates |
| `src/data.py` | API collection, caching, daily aggregation, loading and splitting |
| `src/__init__.py` | Python package marker |
| `data/raw/` | Cached daily API responses |
| `data/processed/daily_prices.csv` | Frozen daily dataset used by the notebooks |
| `outputs/tables/model_development/` | Experiment records and `final_design.json` |
| `outputs/tables/one_day_validation/` | Optional validation exports |
| `outputs/tables/final_test/` | Final test forecasts, scores and design record |

## Running the analysis

### 1. Prepare the environment

The reported analysis used Python 3.11. Create a virtual environment from the project root:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

Use this environment as the notebook kernel in VS Code with the Python and Jupyter extensions. Alternatively, launch `jupyter lab` from the project root.

### 2. Prepare the data

Place the frozen dataset at `data/processed/daily_prices.csv`. It must have the columns `date,NO1,NO3,NO5`, with one row per local delivery date and prices in EUR/kWh.

To rebuild the dataset from the API, run from the project root:

```bash
python -m src.data
```

The collection script's main block defines the requested range. The supplied version requests 2022-01-01 through 2026-12-21, reuses cached JSON files and replaces the processed CSV after successful completion. A full uncached download requires many requests. Use the frozen CSV to reproduce the reported extract; a fresh API download may differ.

### 3. Run the notebooks in order

1. **Notebook 01:** restart the kernel and run all cells to check the dataset and reproduce the exploratory analysis.
2. **Notebook 02:** run the training and validation sections. The reported final choices are `SELECTED_POINT_MODEL = "ARIMA211"` and `SELECTED_INTERVAL_METHOD = "ARMA_GARCH11"`. Run the final save cell with `SAVE_FINAL_DESIGN = True` to create `outputs/tables/model_development/final_design.json`.
3. **Notebook 03:** restart its kernel and run all cells. It reads the saved choices, checks the development-data fingerprint, refits the required models and evaluates the held-out dates.

Validation table exports are controlled by `EXPORT_VALIDATION`; test exports by `EXPORT_TEST`. Changing the dataset or configuration requires rerunning the relevant preceding stages. Do not change model choices in response to test results and continue describing that period as untouched testing.

## Limitations

- Results concern one target area, one-day forecasts and one partial-year test period; no formal significance claim is made for score improvements.
- Residual dependence and heavy tails remain. The Gaussian prediction intervals under-cover on the test period.
- GARCH persistence is near the integrated boundary, so a stable long-run variance is not well established.
- The two-stage procedure omits parameter uncertainty and is not joint ARMA–GARCH estimation.
- A stable fitted level VAR does not prove stationarity of the observed joint process.
- The collection script does not log retrieval dates or publication timestamps. Data handling and availability assumptions are documented in notebook 01.

## Tools

Python, pandas, NumPy, SciPy, Matplotlib, statsmodels, arch and Jupyter. Statistical estimation uses established libraries; the project brings together data preparation, diagnostics, sequential evaluation and interpretation.

**Author:** Eirik Rokk Bache
