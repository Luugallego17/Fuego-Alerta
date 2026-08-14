# 🔥 Fuego-Alerta

**Sistema de alerta temprana de incendios para la Chiquitania (Santa Cruz, Bolivia).**

*Early fire warning system for the Chiquitania region of Bolivia — English below.*

---

## El problema

La Chiquitania es uno de los bosques secos tropicales más grandes y mejor conservados del mundo, y se está quemando. En 2019 los incendios arrasaron más de **3,9 millones de hectáreas** en Santa Cruz; en 2024 Bolivia superó los **10 millones de hectáreas quemadas**, la peor temporada de su historia. Muchas comunidades chiquitanas se enteran del fuego cuando ya lo tienen encima: no existe un canal simple que les avise a tiempo.

## La solución

Fuego-Alerta detecta focos de calor cerca de comunidades chiquitanas usando datos satelitales de la NASA (FIRMS, actualizados varias veces al día), calcula un nivel de riesgo por comunidad y envía alertas por WhatsApp a contactos locales — todo con herramientas gratuitas y de código abierto.

```
Satélites NASA (FIRMS) ──► Focos de calor ──► Riesgo por comunidad ──► Alerta WhatsApp
```

<!-- TODO: screenshot del mapa cuando exista (semana 2) -->

## Cómo funciona

1. **`src/firms_client.py`** descarga los focos de calor activos del área de la Chiquitania (bbox `-63,-19,-57,-15`) desde la [API de FIRMS](https://firms.modaps.eosdis.nasa.gov/api/).
2. **`src/risk_score.py`** cruza los focos con las comunidades de `data/comunidades.geojson` y calcula un score de riesgo según distancia, intensidad (FRP) y cantidad de focos.
3. **`src/alerts.py`** genera y envía el mensaje de alerta por WhatsApp *(en desarrollo — semana 3)*.

## Uso rápido

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar tu API key de FIRMS (gratis e instantánea en
#    https://firms.modaps.eosdis.nasa.gov/api/map_key/)
cp .env.example .env   # y pega tu key en .env

# 3. Descargar los focos de las últimas 48 horas
python -m src.firms_client

# 4. Calcular el riesgo por comunidad
python -m src.risk_score
```

## Stack

- **Python 3.10+** — `requests`, `pandas`, `python-dotenv`
- **NASA FIRMS** — focos de calor VIIRS/MODIS en tiempo casi real
- **GeoJSON** — ubicación de comunidades
- WhatsApp (Twilio/Cloud API) para las alertas — *próximamente*

## Hoja de ruta (4 semanas)

- [x] **Semana 1** — Cliente FIRMS: descargar y filtrar focos de calor
- [ ] **Semana 2** — Score de riesgo por comunidad + mapa interactivo
- [ ] **Semana 3** — Alertas por WhatsApp
- [ ] **Semana 4** — Automatización (correr cada 3 h) y pruebas con una comunidad piloto

---

## English summary

**Fuego-Alerta** is an early fire warning system for the Chiquitania dry forest in Bolivia — one of the largest, best-preserved tropical dry forests on Earth. Fires burned over 3.9 million hectares of Santa Cruz in 2019, and Bolivia's 2024 season surpassed 10 million hectares — its worst on record. Most rural communities have no timely warning channel.

The system pulls active fire detections from **NASA FIRMS**, computes a per-community risk score based on hotspot distance, intensity (FRP) and count, and will deliver **WhatsApp alerts** to local contacts. Built entirely with free, open-source tools: Python, pandas, and open satellite data.

**Status:** week 1 of 4 — FIRMS client working; risk scoring and WhatsApp alerts in progress.

## Licencia / License

[MIT](LICENSE)
