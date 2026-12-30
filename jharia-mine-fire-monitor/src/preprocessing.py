import numpy as np
from src.config import LST_SCALE_FACTOR, LST_OFFSET_KELVIN, KELVIN_TO_CELSIUS


def dn_to_celsius(dn_array: np.ndarray) -> np.ndarray:
    """Convert raw USGS Landsat C2 L2 ST_B10 Digital Numbers to Celsius."""
    kelvin = (dn_array.astype(np.float32) * LST_SCALE_FACTOR) + LST_OFFSET_KELVIN
    return kelvin - KELVIN_TO_CELSIUS


def compute_ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    """Compute Normalized Difference Vegetation Index (NDVI) safely."""
    denom = nir.astype(np.float32) + red.astype(np.float32)
    return np.where(denom == 0, 0.0, (nir - red) / denom)


def build_qa_mask(qa_band: np.ndarray, mask_water: bool = True) -> np.ndarray:
    """
    Returns boolean mask where True = valid land pixel.
    QA_PIXEL bits: 1=Dilated Cloud, 3=Cloud, 4=Cloud Shadow, 7=Water
    """
    dilated_cloud = (qa_band & (1 << 1)) != 0
    cloud = (qa_band & (1 << 3)) != 0
    shadow = (qa_band & (1 << 4)) != 0
    invalid = dilated_cloud | cloud | shadow
    if mask_water:
        water = (qa_band & (1 << 7)) != 0
        invalid = invalid | water
    return ~invalid
