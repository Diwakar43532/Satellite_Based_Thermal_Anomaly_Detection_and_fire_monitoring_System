# Central Configuration & Constants for Jharia Coalfield

JHARIA_BBOX = [86.13, 23.62, 86.50, 23.83]  # [min_lon, min_lat, max_lon, max_lat]
JHARIA_CENTER = [23.74, 86.32]

# USGS Landsat Collection 2 Level-2 Surface Temperature Scaling Constants
LST_SCALE_FACTOR = 0.00341802
LST_OFFSET_KELVIN = 149.0
KELVIN_TO_CELSIUS = 273.15

# Default Anomaly Thresholds
DEFAULT_SUBSURFACE_C = 33.0
DEFAULT_ACTIVE_FIRE_C = 40.0
DEFAULT_Z_SUBSURFACE = 2.0
DEFAULT_Z_SURFACE = 3.0
DEFAULT_NDVI_MAX = 0.45
MIN_HOTSPOT_AREA_SQM = 900.0
