import os
import tempfile
import numpy as np
import pandas as pd
import geopandas as gpd


def parse_uploaded_boundary(file_bytes: bytes, file_name: str) -> gpd.GeoDataFrame:
    """Reads uploaded GeoJSON or zipped Shapefile and reprojects to EPSG:4326."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, file_name)
        with open(path, "wb") as f:
            f.write(file_bytes)
        gdf = gpd.read_file(path)
        if gdf.crs is None:
            gdf = gdf.set_crs(epsg=4326)
        elif gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs(epsg=4326)
        gdf = gdf[gdf.geometry.notnull() & gdf.is_valid].copy()
        gdf["geometry"] = gdf["geometry"].force_2d()
        return gdf


def extract_hotspot_table(lst: np.ndarray, classes: np.ndarray, lats: np.ndarray, lons: np.ndarray, year: int) -> pd.DataFrame:
    """Extracts peak surface fire cells into a ranked GPS hotspot registry."""
    fire_idx = np.argwhere(classes == 2)
    if len(fire_idx) == 0:
        return pd.DataFrame()

    seen = set()
    rows = []
    for r, c in fire_idx:
        bucket = (r // 6, c // 6)
        if bucket in seen:
            continue
        seen.add(bucket)
        sub_lst = lst[max(0, r - 3):r + 4, max(0, c - 3):c + 4]
        sub_cls = classes[max(0, r - 3):r + 4, max(0, c - 3):c + 4]
        peak_c = float(np.nanmax(sub_lst))
        area_ha = round(float(np.sum(sub_cls == 2)) * 1.21, 2)
        lat = round(float(lats[r]), 5)
        lon = round(float(lons[c]), 5)
        rows.append({
            "Hotspot_ID": f"HS-{len(rows) + 1:03d}",
            "Year": year,
            "Latitude": lat,
            "Longitude": lon,
            "Active_Fire_ha": area_ha,
            "Peak_LST_C": round(peak_c, 2),
            "Maps_Link": f"https://www.google.com/maps?q={lat},{lon}",
        })

    df = pd.DataFrame(rows).sort_values(by="Peak_LST_C", ascending=False).reset_index(drop=True)
    df["Hotspot_ID"] = [f"HS-{i + 1:03d}" for i in range(len(df))]
    return df


def compute_colliery_breakdown(gdf: gpd.GeoDataFrame, name_col: str, lst: np.ndarray, classes: np.ndarray, lats: np.ndarray, lons: np.ndarray) -> pd.DataFrame:
    """Computes per-colliery fire area (ha) and peak temperature from raster grid."""
    lon_grid, lat_grid = np.meshgrid(lons, lats)
    pts = gpd.GeoSeries.from_xy(lon_grid.ravel(), lat_grid.ravel(), crs="EPSG:4326")
    lst_flat = lst.ravel()
    cls_flat = classes.ravel()

    results = []
    for _, row in gdf.iterrows():
        inside = pts.within(row.geometry).to_numpy()
        tot_px = int(np.sum(inside))
        if tot_px == 0:
            surf_ha, sub_ha, peak_c = 0.0, 0.0, float("nan")
        else:
            surf_ha = round(float(np.sum(inside & (cls_flat == 2))) * 1.21, 2)
            sub_ha = round(float(np.sum(inside & (cls_flat == 1))) * 1.21, 2)
            peak_c = round(float(np.nanmax(lst_flat[inside])), 2)

        results.append({
            "Colliery": str(row[name_col]),
            "Active_Surface_Fire_ha": surf_ha,
            "Subsurface_Risk_ha": sub_ha,
            "Total_Affected_ha": round(surf_ha + sub_ha, 2),
            "Peak_Temp_C": peak_c,
        })

    return pd.DataFrame(results).sort_values(by="Active_Surface_Fire_ha", ascending=False).reset_index(drop=True)
