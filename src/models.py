"""Små grensesnitt til statsmodels; modellestimeringen gjøres av biblioteket."""
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.api import VAR


def fit_arima(y_train, order=(1, 0, 0), trend=None):
    # AR(p): (p,0,0), MA(q): (0,0,q), ARMA(p,q): (p,0,q).
    # trend=None bruker statsmodels sin standard for valgt differensiering.
    return ARIMA(y_train, order=order, trend=trend).fit()


def forecast_arima(y_train, steps, order=(1, 0, 0)):
    return fit_arima(y_train, order=order).forecast(steps=steps)


def fit_var(Y_train, lags=2):
    # Vurder stasjonaritet/transformasjon FØR funksjonen kalles.
    if lags < 1:
        raise ValueError("Denne hjelpefunksjonen bruker VAR med minst ett lag.")
    return VAR(Y_train).fit(lags)


def select_var_order(Y_train, maxlags=14):
    # Valget kan bli 0. Håndter det eksplisitt før fit_var brukes.
    return VAR(Y_train).select_order(maxlags=maxlags)


def forecast_var(Y_train, steps, lags=2):
    """Returnerer prognoser på samme skala som input, som en NumPy-matrise."""
    result = fit_var(Y_train, lags=lags)
    return result.forecast(Y_train.to_numpy()[-result.k_ar:], steps=steps)
