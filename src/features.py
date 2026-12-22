"""Bygg forklaringsvariabler til Ridge/tre når du kommer til læringsdelen."""
import pandas as pd


def make_lag_features(prices, lags=(0, 1, 2, 7), window=7):
    """Rad t bruker bare priser til og med t.

    Lag 0 forutsetter at prisene for prisdag t er publisert ved prognosetidspunktet.
    Glidende vinduer er bakovervendte, aldri sentrerte.
    """
    if any(lag < 0 for lag in lags) or window < 1:
        raise ValueError("Bruk ikke-negative lag og et positivt vindu.")
    features = {}
    for area in prices:
        for lag in lags:
            features[f"{area}_lag_{lag}"] = prices[area].shift(lag)
        features[f"{area}_mean_{window}"] = prices[area].rolling(window).mean()
    return pd.DataFrame(features, index=prices.index)

# Neste steg: bygg mål for h=1 og h=7 med shift(-h), men behold måldatoen.
# Ved trening på tidspunkt t: ta bare med rader der target_date <= t.
# Tilpass StandardScaler/Pipeline kun på det aktuelle treningsgrunnlaget.
