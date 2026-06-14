"""
01_spatial_join.py

Spatial join: assign each image point to its containing subdistrict polygon.
This is the most common operation in this pipeline - mapping street-level
imagery to administrative boundaries.
"""

import os
import geopandas as gpd

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Load data ---
subdistricts = gpd.read_file("data/bangkok_subdistricts.shp")
images = gpd.read_file("data/image_locations.shp")

print(f"Subdistricts: {len(subdistricts)} polygons")
print(f"Image points: {len(images)} points")

# Both layers must share the same CRS for a spatial join to work correctly.
# Check and reproject if needed.
print(f"\nSubdistricts CRS: {subdistricts.crs}")
print(f"Images CRS:       {images.crs}")

if images.crs != subdistricts.crs:
    images = images.to_crs(subdistricts.crs)
    print("Reprojected images to match subdistricts CRS")

# --- Spatial join ---
# predicate="within" keeps only points that fall inside a polygon.
# how="left" keeps all points; unmatched ones get NaN for polygon columns.
joined = gpd.sjoin(images, subdistricts[["ADM3_PCODE", "ADM3_EN", "geometry"]],
                   how="left", predicate="within")

# Drop the index column added by sjoin
joined = joined.drop(columns=["index_right"])

print(f"\nJoined result: {len(joined)} rows")
print(f"Points outside any subdistrict: {joined['ADM3_PCODE'].isna().sum()}")
print("\nFirst 3 rows:")
print(joined[["filename", "ADM3_PCODE", "ADM3_EN"]].head(3))

# --- Save ---
out_path = f"{OUTPUT_DIR}/images_with_subdistrict.shp"
joined.to_file(out_path, driver="ESRI Shapefile")
print(f"\nSaved to {out_path}")
