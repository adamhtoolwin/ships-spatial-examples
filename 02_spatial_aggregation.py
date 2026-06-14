"""
02_spatial_aggregation.py

Spatial aggregation: count images per subdistrict, split by season.
Depends on the output of 01_spatial_join.py.
"""

import os
import geopandas as gpd
import pandas as pd

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Load the joined data from script 01 ---
joined = gpd.read_file("output/images_with_subdistrict.shp")
subdistricts = gpd.read_file("data/bangkok_subdistricts.shp")

# Drop points that didn't fall in any subdistrict
joined = joined.dropna(subset=["ADM3_PCODE"])

# --- Count images per subdistrict ---
counts = (
    joined
    .groupby("ADM3_PCODE")
    .size()
    .reset_index(name="image_count")
)

# --- Count images per subdistrict per season ---
season_counts = (
    joined
    .groupby(["ADM3_PCODE", "season"])
    .size()
    .unstack(fill_value=0)  # one column per season
    .reset_index()
)

# Rename columns to be explicit
season_counts.columns.name = None
season_counts = season_counts.rename(columns={
    "dry":  "count_dry",
    "wet":  "count_wet",
})

# --- Merge counts back onto the polygon GeoDataFrame ---
# This preserves geometry and keeps subdistricts with zero images (left join).
result = subdistricts.merge(counts, on="ADM3_PCODE", how="left")
result = result.merge(season_counts, on="ADM3_PCODE", how="left")
result["image_count"] = result["image_count"].fillna(0).astype(int)

# --- Summary stats ---
print("Image count per subdistrict:")
print(result["image_count"].describe().round(1))
print(f"\nSubdistricts with zero images: {(result['image_count'] == 0).sum()}")
print(f"Top 5 subdistricts by image count:")
print(result[["ADM3_EN", "image_count"]].sort_values("image_count", ascending=False).head())

# --- Save ---
out_path = f"{OUTPUT_DIR}/subdistricts_image_counts.shp"
result.to_file(out_path, driver="ESRI Shapefile")
print(f"\nSaved to {out_path}")
