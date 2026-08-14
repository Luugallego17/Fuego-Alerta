"""Score de riesgo por comunidad a partir de los focos de calor de FIRMS.

Idea simple para empezar: para cada comunidad se miran los focos dentro de
un radio (20 km por defecto) y se combinan tres señales:

  - cuántos focos hay (más focos = más riesgo)
  - qué tan cerca está el más cercano (más cerca = más riesgo)
  - qué tan intensos son (FRP total, en megavatios)

El resultado se clasifica en BAJO / MEDIO / ALTO / CRÍTICO.
"""

import json
import math
from pathlib import Path

import pandas as pd

RADIO_KM = 20.0
COMUNIDADES_PATH = Path("data/comunidades.geojson")
FOCOS_PATH = Path("data/focos_recientes.csv")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia en km entre dos puntos (fórmula de haversine)."""
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return 2 * r * math.asin(math.sqrt(a))


def load_comunidades(path: Path = COMUNIDADES_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        geojson = json.load(f)
    return [
        {
            "nombre": feat["properties"]["nombre"],
            "lon": feat["geometry"]["coordinates"][0],
            "lat": feat["geometry"]["coordinates"][1],
        }
        for feat in geojson["features"]
    ]


def score_comunidad(comunidad: dict, focos: pd.DataFrame, radio_km: float = RADIO_KM) -> dict:
    """Calcula el riesgo de una comunidad frente a un DataFrame de focos."""
    if focos.empty:
        cercanos = focos
    else:
        distancias = focos.apply(
            lambda f: haversine_km(comunidad["lat"], comunidad["lon"], f["latitude"], f["longitude"]),
            axis=1,
        )
        cercanos = focos[distancias <= radio_km].assign(distancia_km=distancias[distancias <= radio_km])

    n = len(cercanos)
    if n == 0:
        return {**comunidad, "focos": 0, "dist_min_km": None, "frp_total": 0.0, "score": 0.0, "nivel": "BAJO"}

    dist_min = float(cercanos["distancia_km"].min())
    frp_total = float(cercanos["frp"].sum()) if "frp" in cercanos else 0.0

    # Pesos elegidos a ojo para el prototipo; calibrar con incendios históricos.
    score = n * 1.0 + (radio_km - dist_min) * 2.0 + frp_total / 50.0

    if dist_min <= 5 or score >= 60:
        nivel = "CRÍTICO"
    elif score >= 30:
        nivel = "ALTO"
    elif score >= 10:
        nivel = "MEDIO"
    else:
        nivel = "BAJO"

    return {**comunidad, "focos": n, "dist_min_km": round(dist_min, 1), "frp_total": round(frp_total, 1), "score": round(score, 1), "nivel": nivel}


def evaluar_todas(focos: pd.DataFrame, radio_km: float = RADIO_KM) -> pd.DataFrame:
    resultados = [score_comunidad(c, focos, radio_km) for c in load_comunidades()]
    return pd.DataFrame(resultados).sort_values("score", ascending=False)


def main() -> None:
    if not FOCOS_PATH.exists():
        raise SystemExit(f"No existe {FOCOS_PATH}. Corre primero: python -m src.firms_client")

    focos = pd.read_csv(FOCOS_PATH)
    tabla = evaluar_todas(focos)
    print(f"Riesgo por comunidad (radio {RADIO_KM:.0f} km, {len(focos)} focos analizados):\n")
    print(tabla[["nombre", "nivel", "score", "focos", "dist_min_km", "frp_total"]].to_string(index=False))


if __name__ == "__main__":
    main()
