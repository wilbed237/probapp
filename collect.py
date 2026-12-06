"""Collecte : API publique (Open-Meteo), CSV/Excel, saisie manuelle."""
import io
import numpy as np
import pandas as pd
import requests

MAX_ROWS = 100_000


def parse_manual(text: str):
    vals = []
    for tok in text.replace(";", " ").replace(",", ".").split():
        try:
            vals.append(float(tok))
        except ValueError:
            raise ValueError(f"Valeur invalide : « {tok} »")
    if not vals:
        raise ValueError("Aucune valeur saisie.")
    return vals


def read_file(upload) -> pd.DataFrame:
    name = upload.name.lower()
    if name.endswith(".csv"):
        df = pd.read_csv(upload, sep=None, engine="python")
    elif name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(upload)
    else:
        raise ValueError("Format non supporté (CSV ou Excel).")
    if len(df) > MAX_ROWS:
        raise ValueError("Fichier trop volumineux.")
    return df


def fetch_open_meteo(lat: float, lon: float, start: str, end: str, variable="precipitation_sum"):
    """Données météo journalières réelles (API publique gratuite Open-Meteo, archive ERA5)."""
    r = requests.get("https://archive-api.open-meteo.com/v1/archive", timeout=20, params={
        "latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
        "daily": variable, "timezone": "auto"})
    r.raise_for_status()
    d = r.json()["daily"]
    df = pd.DataFrame({"date": d["time"], "value": d[variable]}).dropna()
    return df, r.url
