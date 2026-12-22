"""Enkle referanser, prognosefeil og ekspanderende evaluering.

Velg modeller på validering først. Kjør slutt-test etter at valgene er fryst.
"""
import numpy as np
import pandas as pd


def last_value_forecast(history, steps):
    return np.repeat(float(history.iloc[-1]), steps)


def regression_metrics(y_true, y_pred):
    actual = np.asarray(y_true, dtype=float)
    predicted = np.asarray(y_pred, dtype=float)
    if actual.ndim != 1 or actual.shape != predicted.shape or not actual.size:
        raise ValueError("Forventer to ikke-tomme éndimensjonale arrayer med lik form.")
    if not (np.isfinite(actual).all() and np.isfinite(predicted).all()):
        raise ValueError("Metrikkene krever endelige verdier.")
    errors = actual - predicted
    return {"MAE": float(np.mean(np.abs(errors))),
            "RMSE": float(np.sqrt(np.mean(errors ** 2)))}


def rolling_forecast(y, forecast_fn, *, origin_start, target_end, horizons=(1, 7)):
    """Ekspanderende evaluering av én serie med daglig frekvens.

    forecast_fn(history, steps) returnerer en prognose for ALLE neste steps.
    Funksjonen får kun observasjoner til og med origin.
    origin_start = dato for første prognose, target_end = siste tillatte måldato.
    Alle horisonter bruker samme prognosetidspunkter. Manglende dager avvises.
    Dette er en grunnsløyfe, uten hyperparametersøk, skalering eller ML-mål.
    """
    hs = tuple(sorted(set(horizons)))
    if not hs or any(not isinstance(h, int) or isinstance(h, bool) or h < 1 for h in hs):
        raise ValueError("Horisonter må være positive heltall.")
    if not isinstance(y.index, pd.DatetimeIndex) or y.empty:
        raise ValueError("Forventer ikke-tom Series med DatetimeIndex.")
    if not y.index.equals(pd.date_range(y.index.min(), y.index.max(), freq="D")):
        raise ValueError("Serien må være sortert, unik og ha alle kalenderdager.")
    if not np.isfinite(y.to_numpy(dtype=float)).all():
        raise ValueError("Serien inneholder manglende eller uendelige verdier.")
    cutoff = pd.Timestamp(target_end)
    rows = []
    for i, origin in enumerate(y.index):
        if origin < pd.Timestamp(origin_start) or i + max(hs) >= len(y):
            continue
        if y.index[i + max(hs)] > cutoff:
            continue
        history = y.iloc[:i + 1].copy()
        prediction = np.asarray(forecast_fn(history, max(hs)), dtype=float)
        if prediction.shape != (max(hs),) or not np.isfinite(prediction).all():
            raise ValueError("Prognosefunksjonen må returnere én endelig verdi per steg.")
        for h in hs:
            rows.append({"origin": origin, "target_date": y.index[i+h],
                         "horizon": h, "y_true": float(y.iloc[i+h]),
                         "y_pred": float(prediction[h-1])})
    if not rows:
        raise ValueError("Ingen gyldige prognosetidspunkter med disse datoene.")
    return pd.DataFrame(rows)
