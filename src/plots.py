"""Figurer. Funksjonen returnerer figuren slik at du kan redigere den videre."""
import matplotlib.pyplot as plt
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf


def plot_acf_pacf(y, lags=30, title="ACF og PACF"):
    if len(y) < 8 or y.isna().any() or y.nunique() < 2:
        raise ValueError("Trenger minst åtte observasjoner, uten hull og med variasjon.")
    lags = min(lags, len(y) // 2 - 1)
    if lags < 1:
        raise ValueError("For få observasjoner for valgt lagantall.")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    plot_acf(y, lags=lags, ax=axes[0])
    plot_pacf(y, lags=lags, method="ywm", ax=axes[1])
    fig.suptitle(title)
    fig.tight_layout()
    return fig
