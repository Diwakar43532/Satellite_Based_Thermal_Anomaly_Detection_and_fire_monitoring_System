import folium
import numpy as np
from src.config import JHARIA_BBOX, JHARIA_CENTER


def create_thermal_folium_map(
    lst: np.ndarray,
    classes: np.ndarray,
    hotspots_df,
    colliery_gdf=None,
    name_col: str = None,
):
    """Builds a zero-API-key Folium map with Esri World Imagery & OpenStreetMap."""
    m = folium.Map(location=JHARIA_CENTER, zoom_start=12, tiles=None, control_scale=True)

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery",
        name="Satellite (Esri World Imagery)",
        overlay=False,
        control=True,
        show=True,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
        attr="Esri Reference",
        name="Place & Road Labels",
        overlay=True,
        control=True,
        show=True,
    ).add_to(m)

    folium.TileLayer(
        tiles="OpenStreetMap",
        name="Street Map (OpenStreetMap)",
        overlay=False,
        control=True,
        show=False,
    ).add_to(m)

    rows, cols = classes.shape
    rgba = np.zeros((rows, cols, 4), dtype=np.uint8)
    rgba[classes == 0] = [59, 15, 112, 95]
    rgba[classes == 1] = [249, 115, 22, 195]
    rgba[classes == 2] = [220, 38, 38, 230]

    min_lon, min_lat, max_lon, max_lat = JHARIA_BBOX
    folium.raster_layers.ImageOverlay(
        image=rgba,
        bounds=[[min_lat, min_lon], [max_lat, max_lon]],
        name="Thermal Anomaly Layer",
        opacity=0.85,
        interactive=True,
    ).add_to(m)

    if colliery_gdf is not None and name_col is not None:
        folium.GeoJson(
            colliery_gdf[[name_col, "geometry"]],
            name="BCCL Colliery Boundaries",
            style_function=lambda _: {"color": "#facc15", "weight": 2, "fillOpacity": 0.05},
            tooltip=folium.GeoJsonTooltip(fields=[name_col], aliases=["Colliery:"]),
        ).add_to(m)

    if hotspots_df is not None and not hotspots_df.empty:
        fg = folium.FeatureGroup(name="Detected Fire Hotspots")
        for _, row in hotspots_df.iterrows():
            folium.CircleMarker(
                location=[row["Latitude"], row["Longitude"]],
                radius=6,
                color="#fef08a",
                weight=1.5,
                fill=True,
                fill_color="#ef4444",
                fill_opacity=0.9,
                tooltip=f"{row['Hotspot_ID']} | Peak: {row['Peak_LST_C']} °C | Area: {row['Active_Fire_ha']} ha",
            ).add_to(fg)
        fg.add_to(m)

    folium.LayerControl(collapsed=True).add_to(m)
    return m
