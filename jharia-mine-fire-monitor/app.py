import streamlit as st
import geopandas as gpd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_folium import st_folium

from src.config import DEFAULT_SUBSURFACE_C, DEFAULT_ACTIVE_FIRE_C, DEFAULT_Z_SUBSURFACE, DEFAULT_Z_SURFACE, DEFAULT_NDVI_MAX
from src.ingestion import generate_offline_demo_scene, fetch_open_stac_scene, get_multiyear_summary_df
from src.anomaly_engine import classify_thermal_anomalies
from src.spatial_analytics import parse_uploaded_boundary, extract_hotspot_table, compute_colliery_breakdown
from src.map_builder import create_thermal_folium_map

st.set_page_config(page_title="Jharia Mine Fire Monitor | BCCL", page_icon="🔥", layout="wide")

st.title("🔥 Jharia Coalfield Thermal Anomaly & Mine Fire Monitor")
st.caption("Spatio-Temporal Land Surface Temperature (LST) Analysis, Subsurface/Surface Fire Thresholding & Multi-Year Progression Mapping across BCCL Mining Areas")

with st.sidebar:
    st.header("1. Data Ingestion Mode")
    backend = st.radio(
        "Select Satellite Backend",
        ["Built-in Winter Demo (2020/2023/2026)", "Live Open STAC (Planetary Computer)"],
        index=0,
    )
    target_year = st.selectbox("Target Winter Season", [2026, 2023, 2020], index=0)

    st.header("2. Thermal Processing & QA")
    mask_water = st.checkbox("Mask Damodar River / Water", value=True)
    method_label = st.selectbox("Anomaly Thresholding Method", ["Hybrid (Winter Cutoffs + Z-Score)", "Adaptive Z-Score Only", "Fixed Winter Cutoffs"])
    method_key = {"Hybrid (Winter Cutoffs + Z-Score)": "hybrid", "Adaptive Z-Score Only": "zscore", "Fixed Winter Cutoffs": "fixed"}[method_label]

    c1, c2 = st.columns(2)
    sub_c = c1.number_input("Subsurface (°C)", value=DEFAULT_SUBSURFACE_C, step=0.5)
    fire_c = c2.number_input("Active Fire (°C)", value=DEFAULT_ACTIVE_FIRE_C, step=0.5)
    z_sub = st.slider("Statistical Multiplier (kσ)", 1.5, 3.0, DEFAULT_Z_SUBSURFACE, 0.1)
    ndvi_max = st.slider("Vegetation Mask Cutoff (NDVI)", 0.2, 0.6, DEFAULT_NDVI_MAX, 0.05)

    st.header("3. BCCL Colliery Boundary")
    uploaded_file = st.file_uploader("Upload GeoJSON or Zipped Shapefile", type=["geojson", "json", "zip"])

if uploaded_file is not None:
    colliery_gdf = parse_uploaded_boundary(uploaded_file.getvalue(), uploaded_file.name)
    name_col = [c for c in colliery_gdf.columns if c != "geometry"][0]
else:
    from pathlib import Path

    BASE_DIR = Path(__file__).resolve().parent
    geojson_path = BASE_DIR / "data" / "boundaries" / "bccl_collieries_sample.geojson"
    colliery_gdf = gpd.read_file(geojson_path)
    name_col = "Colliery"

if backend == "Live Open STAC (Planetary Computer)":
    try:
        with st.spinner("Querying Microsoft Planetary Computer STAC for Landsat 8/9..."):
            lst, valid_mask, ndvi, lats, lons, meta = fetch_open_stac_scene(target_year)
    except Exception as e:
        st.warning(f"Live STAC unavailable ({e}). Falling back to Built-in Winter Demo.")
        lst, valid_mask, ndvi, lats, lons, meta = generate_offline_demo_scene(target_year)
else:
    lst, valid_mask, ndvi, lats, lons, meta = generate_offline_demo_scene(target_year)

if not mask_water:
    valid_mask = ~(lst != lst)

classes, diag = classify_thermal_anomalies(
    lst_c=lst,
    valid_mask=valid_mask,
    ndvi=ndvi,
    method=method_key,
    sub_cutoff_c=sub_c,
    fire_cutoff_c=fire_c,
    z_sub=z_sub,
    z_surf=DEFAULT_Z_SURFACE,
    ndvi_max=ndvi_max,
)

hotspots_df = extract_hotspot_table(lst, classes, lats, lons, target_year)
colliery_df = compute_colliery_breakdown(colliery_gdf, name_col, lst, classes, lats, lons)
trend_df = get_multiyear_summary_df()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Target Epoch", meta["acq_date"], "Landsat 8/9 TIRS")
k2.metric("Peak Surface Temp", f"{float(lst.max()):.1f} °C", f"Bg mu={diag['mean_lst_c']}C, sd={diag['std_lst_c']}C")
k3.metric("Active Surface Fire", f"{colliery_df['Active_Surface_Fire_ha'].sum():.1f} ha", f"Cutoff >= {diag['eff_surf_c']}C")
k4.metric("Subsurface Risk", f"{colliery_df['Subsurface_Risk_ha'].sum():.1f} ha", f"Cutoff >= {diag['eff_sub_c']}C")
k5.metric("Detected Clusters", f"{len(hotspots_df)} zones", "Min 1 pixel (900 m2)")

tab1, tab2, tab3, tab4 = st.tabs([
    "Thermal Map & Hotspots",
    "Multi-Year Progression",
    "BCCL Colliery Analytics",
    "Hotspot Coordinates & Export",
])

with tab1:
    map_col, diag_col = st.columns([2.2, 1])
    with map_col:
        st.subheader(f"Thermal Anomaly Map — {target_year} (Winter)")
        m = create_thermal_folium_map(lst, classes, hotspots_df, colliery_gdf, name_col)
        st_folium(m, width=None, height=480, returned_objects=[])

    with diag_col:
        st.subheader("USGS LST & QA Diagnostics")
        st.latex(r"ST_{^\circ C} = (DN \times 0.00341802) + 149.0 - 273.15")
        diag_md = (
            f"* **Scene ID:** `{meta['scene_id']}`\n"
            f"* **Acquisition Date:** `{meta['acq_date']}`\n"
            f"* **Valid Pixels:** `{diag['valid_pixels']:,}` ({diag['valid_pct']}%)\n"
            f"* **Cloud/Shadow Masked:** `{meta['cloud_masked_px']}` px\n"
            f"* **Water Masked:** `{meta['water_masked_px']}` px\n"
            f"* **Subsurface Cutoff:** `{diag['eff_sub_c']} °C`\n"
            f"* **Active Fire Cutoff:** `{diag['eff_surf_c']} °C`\n"
            f"* **Detected Clusters:** `{len(hotspots_df)}`"
        )
        st.markdown(diag_md)

with tab2:
    st.subheader("Multi-Year Fire Progression (2020 -> 2026)")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=trend_df["Year"], y=trend_df["Surface_Fire_ha"], name="Active Surface Fire (ha)", marker_color="#dc2626"))
    fig.add_trace(go.Bar(x=trend_df["Year"], y=trend_df["Subsurface_Risk_ha"], name="Subsurface Risk (ha)", marker_color="#f59e0b"))
    fig.update_layout(barmode="stack", xaxis_title="Winter Season", yaxis_title="Affected Area (Hectares)", height=400)
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader(f"Colliery-Wise Fire Breakdown ({target_year})")
    c_left, c_right = st.columns([1, 1.2])
    with c_left:
        fig_c = px.bar(colliery_df, x="Total_Affected_ha", y="Colliery", orientation="h", color="Peak_Temp_C", color_continuous_scale="YlOrRd")
        fig_c.update_layout(yaxis={"categoryorder": "total ascending"}, height=360)
        st.plotly_chart(fig_c, use_container_width=True)
    with c_right:
        st.dataframe(colliery_df, use_container_width=True, hide_index=True)
        st.download_button("Download Colliery Breakdown CSV", colliery_df.to_csv(index=False).encode("utf-8"), f"bccl_colliery_breakdown_{target_year}.csv", "text/csv")

with tab4:
    st.subheader(f"Detected Fire Hotspots ({target_year})")
    st.dataframe(
        hotspots_df,
        use_container_width=True,
        hide_index=True,
        column_config={"Maps_Link": st.column_config.LinkColumn("Satellite Check", display_text="Open Google Maps")},
    )
    st.download_button("Download Hotspot Coordinates CSV", hotspots_df.to_csv(index=False).encode("utf-8"), f"jharia_hotspots_{target_year}.csv", "text/csv")
