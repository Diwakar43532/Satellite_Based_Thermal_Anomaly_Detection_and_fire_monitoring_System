import numpy as np


def classify_thermal_anomalies(
    lst_c: np.ndarray,
    valid_mask: np.ndarray,
    ndvi: np.ndarray = None,
    method: str = "hybrid",
    sub_cutoff_c: float = 33.0,
    fire_cutoff_c: float = 40.0,
    z_sub: float = 2.0,
    z_surf: float = 3.0,
    ndvi_max: float = 0.45,
):
    """
    Classifies pixels into:
      0 = Normal / Masked
      1 = Subsurface Thermal Anomaly
      2 = Active Surface Fire Hotspot
    """
    clean_lst = np.where(valid_mask, lst_c, np.nan)
    mean_lst = float(np.nanmean(clean_lst))
    std_lst = float(np.nanstd(clean_lst))

    non_veg = np.ones_like(valid_mask, dtype=bool)
    if ndvi is not None:
        non_veg = ndvi < ndvi_max

    usable = valid_mask & non_veg & ~np.isnan(clean_lst)

    z_sub_temp = mean_lst + z_sub * std_lst
    z_surf_temp = mean_lst + z_surf * std_lst

    if method == "zscore":
        eff_sub = z_sub_temp
        eff_surf = z_surf_temp
    elif method == "fixed":
        eff_sub = sub_cutoff_c
        eff_surf = fire_cutoff_c
    else:  # hybrid
        eff_sub = max(sub_cutoff_c, z_sub_temp)
        eff_surf = max(fire_cutoff_c, z_surf_temp)

    classes = np.zeros(lst_c.shape, dtype=np.uint8)
    classes[usable & (clean_lst >= eff_sub) & (clean_lst < eff_surf)] = 1
    classes[usable & (clean_lst >= eff_surf)] = 2

    diagnostics = {
        "mean_lst_c": round(mean_lst, 2),
        "std_lst_c": round(std_lst, 2),
        "eff_sub_c": round(eff_sub, 2),
        "eff_surf_c": round(eff_surf, 2),
        "valid_pixels": int(np.sum(valid_mask)),
        "valid_pct": round(float(np.mean(valid_mask)) * 100, 1),
    }
    return classes, diagnostics
