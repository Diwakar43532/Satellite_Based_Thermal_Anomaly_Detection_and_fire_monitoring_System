import ee
import pandas as pd

# Standalone CLI script to compute 2020-2026 fire trends via Google Earth Engine
ee.Initialize()
jharia_aoi = ee.Geometry.Rectangle([86.13, 23.62, 86.50, 23.83])

def prep(img):
    qa = img.select("QA_PIXEL")
    mask = qa.bitwiseAnd(1 << 1).eq(0).And(qa.bitwiseAnd(1 << 3).eq(0)).And(qa.bitwiseAnd(1 << 4).eq(0))
    lst = img.select("ST_B10").multiply(0.00341802).add(149.0).subtract(273.15).rename("LST_C")
    return img.addBands(lst).updateMask(mask).clip(jharia_aoi)

records = []
for yr in [2020, 2023, 2026]:
    col = (
        ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
        .merge(ee.ImageCollection("LANDSAT/LC09/C02/T1_L2"))
        .filterBounds(jharia_aoi)
        .filterDate(f"{yr - 1}-11-01", f"{yr}-02-28")
        .filter(ee.Filter.lt("CLOUD_COVER", 20))
        .map(prep)
    )
    comp = col.median().select("LST_C")
    stats = comp.reduceRegion(ee.Reducer.mean().combine(ee.Reducer.stdDev(), sharedInputs=True), jharia_aoi, 30).getInfo()
    mu, sigma = stats["LST_C_mean"], stats["LST_C_stdDev"]
    fire_area = comp.gt(mu + 3 * sigma).multiply(ee.Image.pixelArea()).divide(1e4).reduceRegion(ee.Reducer.sum(), jharia_aoi, 30).getInfo()
    records.append({"Year": yr, "Mean_LST_C": round(mu, 2), "Active_Fire_ha": round(fire_area["LST_C"], 2)})

pd.DataFrame(records).to_csv("jharia_gee_trends.csv", index=False)
print("Saved jharia_gee_trends.csv")
