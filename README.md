# Jharia Coalfield Thermal Anomaly & Mine Fire Monitor

An interactive geospatial web dashboard built for **Bharat Coking Coal Limited (BCCL), Dhanbad** to monitor surface and subsurface coal seam fires across the **Jharia Coalfield** using multi-spectral **Landsat 8/9** winter satellite imagery.

[![Live Demo](https://img.shields.io/badge/Live%20Dashboard-Streamlit%20Cloud-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://satellitebasedthermalanomalydetectionandfiremonitoringsystem-y.streamlit.app/)
[![GitHub Repo](https://img.shields.io/badge/Source%20Code-GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Diwakar43532/Satellite_Based_Thermal_Anomaly_Detection_and_fire_monitoring_System)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://docs.python.org/)
[![Landsat](https://img.shields.io/badge/Satellite-Landsat%208%2F9%20L2-0B3D91?style=for-the-badge)](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products)

---
An interactive geospatial web dashboard for detecting, classifying, and monitoring coal mine fires across the **Jharia Coalfield** (for **Bharat Coking Coal Limited — BCCL**) using **Landsat 8/9 Collection 2 Level-2** thermal infrared imagery.

- **Live Web App:** [https://satellitebasedthermalanomalydetectionandfiremonitoringsystem-y.streamlit.app/](https://satellitebasedthermalanomalydetectionandfiremonitoringsystem-y.streamlit.app/)
- **GitHub Repository:** [https://github.com/Diwakar43532/Satellite_Based_Thermal_Anomaly_Detection_and_fire_monitoring_System.git](https://github.com/Diwakar43532/Satellite_Based_Thermal_Anomaly_Detection_and_fire_monitoring_System.git)

---

## Key Features

* **Multi-Mode Satellite Data Ingestion:** Supports **Live Open STAC** (Microsoft Planetary Computer, no API key required), **Google Earth Engine (GEE)** batch processing, and a **Built-in Winter Demo** (`2020`, `2023`, `2026`) for offline field demonstrations.
* **Radiometric Calibration & QA Masking:** Converts raw Landsat Collection 2 Level-2 Thermal Band 10 (`ST_B10`) Digital Numbers into calibrated Celsius temperatures, and strips out clouds, cloud shadows, and Damodar River water via `QA_PIXEL` bitmasking.
* **NDVI Vegetation Filtering:** Masks dense foliage ($\text{NDVI} \ge 0.45$) to isolate bare mining benches, coal dumps, and overburden strata.
* **Adaptive Thermal Thresholding (3 Modes):** Dynamically switch between **Adaptive Z-Score**, **Fixed Winter Cutoffs**, and **Hybrid** classification using real-time sidebar sliders.
* **Interactive Satellite Mapping:** Renders color-coded RGBA thermal anomaly layers, colliery boundaries, and clickable red fire hotspot markers over free **Esri World Imagery** and **OpenStreetMap** using **Folium**.
* **BCCL Colliery-Level Zonal Analytics:** Pre-loaded with sample leasehold boundaries (Kusunda, Ena, Lodna, Bastacolla, Block-II) and supports uploading custom `.geojson` or zipped `.shp` colliery boundaries.
* **Multi-Year Progression Tracking (2020–2026):** Stacked bar charts comparing **Active Surface Fire (ha)** vs. **Subsurface Risk (ha)** across post-monsoon winter seasons.
* **Field-Ready Hotspot Registry & Export:** Generates ranked GPS hotspot tables (`HS-001`, `HS-002`, etc.) with exact Latitude/Longitude coordinates, peak LST ($^\circ\text{C}$), direct **Google Maps** links, and one-click **CSV downloads**.

---

## Methodology & Formulas

1. **Seasonal Window:** Strictly uses post-monsoon **winter imagery (November–February)** with low cloud cover ($< 15\text{--}20\%$) to minimize solar heating noise on dark coal dumps and maximize thermal contrast against true coal seam fires.
2. **Land Surface Temperature (LST) Calibration (`ST_B10`):**
   $$\text{LST}\ (^\circ\text{C}) = (\text{DN} \times 0.00341802) + 149.0 - 273.15$$
3. **Normalized Difference Vegetation Index (NDVI):**
   $$\text{NDVI} = \frac{\text{NIR} - \text{Red}}{\text{NIR} + \text{Red}}$$
4. **Adaptive Z-Score Classification:**
   $$Z = \frac{\text{LST} - \mu}{\sigma}$$
   * **Class `0` (Normal / Masked):** Background strata, water, clouds, shadows, or dense vegetation.
   * **Class `1` (Subsurface Fire Risk):** $2.0 < Z \le 3.0$ (or $\ge 33^\circ\text{C}$ fixed winter cutoff).
   * **Class `2` (Active Surface Fire):** $Z > 3.0$ (or $\ge 40^\circ\text{C}$ fixed winter cutoff).

---

## Working Pipeline

```text
[ 1. Ingest Satellite Data ]  ──►  Landsat 8/9 Winter Scenes (Nov–Feb, Cloud < 15%)
              │
              ▼
[ 2. Clean & Calibrate     ]  ──►  QA_PIXEL Bitmask + NDVI Mask + LST (°C) Calibration
              │
              ▼
[ 3. Anomaly Detection     ]  ──►  Regional Mean (μ), Std. Dev. (σ) & Z-Score Thresholding
              │
              ▼
[ 4. Spatial Analytics     ]  ──►  BCCL Colliery Area (ha) + GPS Hotspot Landmarks (HS-001...)
              │
              ▼
[ 5. Visualize & Export    ]  ──►  Esri/Folium Map + Plotly Trends + CSV Downloads
```

---

## Project Structure

```text
jharia-mine-fire-monitor/
├── app.py                      # Main Streamlit web dashboard & UI controller
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── src/
│   ├── config.py               # Bounding boxes, USGS constants & default parameters
│   ├── ingestion.py            # Live STAC, GEE, and built-in offline demo data loaders
│   ├── preprocessing.py        # QA_PIXEL bitmasking, NDVI & LST calibration
│   ├── anomaly_engine.py       # Z-score, fixed & hybrid thermal anomaly classification
│   ├── spatial_analytics.py    # GeoPandas colliery zonal stats & GPS hotspot extraction
│   └── map_builder.py          # Folium satellite map & RGBA thermal overlay builder
├── data/                       # Sample colliery boundaries (.geojson) & demo assets
└── docs/                       # Internship report, defense slides & workflow diagrams
```

---

## Getting Started (Local Setup)

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/jharia-mine-fire-monitor.git
cd jharia-mine-fire-monitor
```

### 2. Create & Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Dashboard
```bash
streamlit run app.py
```
The dashboard will open automatically in your browser at `http://localhost:8501` (or `http://localhost:8502` if port `8501` is busy).

---

## Limitations

* **Spatial Resolution (30m Pixels):** Landsat `ST_B10` imagery is resampled to 30m × 30m; small incipient fissures ($< 900\ \text{m}^2$) may be averaged out with cooler surrounding ground.
* **Cloud & Smoke Interference:** Optical and thermal infrared bands cannot penetrate thick clouds, fog, or heavy smoke plumes.
* **Surface-Only Measurement:** Measures only Land Surface Temperature (LST); deep underground fires without surface heat flux or vents cannot be detected directly.
* **Revisit Cycle:** Combined Landsat 8/9 revisit time is ~8 days (16 days per satellite), limiting real-time day-to-day tracking.

---

## Future Scope

* Integrate higher-resolution **Sentinel-2 / ASTER** imagery for finer crack-level monitoring.
* Pair satellite detections with **UAV (drone) thermal thermography** for local ground-truthing.
* Add **Machine Learning / Deep Learning** models to forecast fire spread direction and speed.

---

## References & Documentation

* [Python Documentation](https://docs.python.org/)
* [Streamlit Documentation](https://docs.streamlit.io/)
* [GeoPandas Documentation](https://geopandas.org/)
* [Folium Documentation](https://python-visualization.github.io/folium/)
* [Plotly Python Documentation](https://plotly.com/python/)
* [NumPy Documentation](https://numpy.org/doc/)
* [USGS Landsat Collection 2 Level-2 Science Products](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products)
* [USGS Landsat 8–9 Collection 2 Level-2 Science Product Guide](https://www.usgs.gov/media/files/landsat-8-9-collection-2-level-2-science-product-guide)
* [LST Trend Analysis 2000–2025 Using Landsat & Python (YouTube)](https://www.youtube.com/watch?v=naVPz_7so3M)

---

## Author

Developed as a 2nd-Year CSE Internship Project at **Bharat Coking Coal Limited (BCCL), Dhanbad**.
