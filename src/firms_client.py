"""Cliente de NASA FIRMS: descarga focos de calor activos de la Chiquitania.

La API de área de FIRMS devuelve un CSV con una fila por foco detectado:
latitud, longitud, brillo, fecha/hora de adquisición, satélite, confianza
y FRP (Fire Radiative Power, la intensidad del fuego en megavatios).

Documentación: https://firms.modaps.eosdis.nasa.gov/api/area/
"""

import io
import os

import pandas as pd
import requests
from dotenv import load_dotenv

BASE_URL = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"

# Bounding box de la Chiquitania: west,south,east,north
CHIQUITANIA_BBOX = "-63,-19,-57,-15"

# VIIRS (satélite Suomi NPP) tiene mejor resolución que MODIS (375 m vs 1 km).
# Otras opciones: VIIRS_NOAA20_NRT, VIIRS_NOAA21_NRT, MODIS_NRT.
DEFAULT_SOURCE = "VIIRS_SNPP_NRT"


def get_api_key() -> str:
    load_dotenv()
    key = os.getenv("FIRMS_API_KEY")
    if not key:
        raise RuntimeError(
            "Falta FIRMS_API_KEY. Copia .env.example a .env y pega tu key "
            "(gratis en https://firms.modaps.eosdis.nasa.gov/api/map_key/)."
        )
    return key


def fetch_hotspots(
    days: int = 2,
    bbox: str = CHIQUITANIA_BBOX,
    source: str = DEFAULT_SOURCE,
    api_key: str | None = None,
) -> pd.DataFrame:
    """Descarga los focos de calor de los últimos `days` días (máx. 10).

    Devuelve un DataFrame con columnas como latitude, longitude, acq_date,
    acq_time, confidence y frp. Si no hay focos, el DataFrame viene vacío.
    """
    if not 1 <= days <= 10:
        raise ValueError("FIRMS solo acepta entre 1 y 10 días hacia atrás.")

    key = api_key or get_api_key()
    url = f"{BASE_URL}/{key}/{source}/{bbox}/{days}"

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    # Si la key es inválida, FIRMS responde 200 con un mensaje en vez de CSV.
    if response.text.startswith("Invalid"):
        raise RuntimeError(f"FIRMS rechazó la solicitud: {response.text.strip()}")

    df = pd.read_csv(io.StringIO(response.text))
    if not df.empty:
        df["acq_datetime"] = pd.to_datetime(
            df["acq_date"] + " " + df["acq_time"].astype(str).str.zfill(4),
            format="%Y-%m-%d %H%M",
            utc=True,
        )
    return df


def main() -> None:
    df = fetch_hotspots(days=2)
    if df.empty:
        print("Sin focos de calor en las últimas 48 horas. 🌧️")
        return

    print(f"🔥 {len(df)} focos de calor en la Chiquitania (últimas 48 h)")
    print(df[["latitude", "longitude", "acq_datetime", "confidence", "frp"]].head(20))

    os.makedirs("data", exist_ok=True)
    out = "data/focos_recientes.csv"
    df.to_csv(out, index=False)
    print(f"Guardado en {out}")


if __name__ == "__main__":
    main()
