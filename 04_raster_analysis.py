"""
04_raster_analysis.py

Raster analysis: extract population values at image points and aggregate
mean population density to subdistrict level.

Uses rasterstats for fast zonal statistics without manual pixel looping.
"""

import os
import geopandas as gpd
import rasterio
from rasterio.plot import show as raster_show
import numpy as np
import matplotlib.pyplot as plt
from rasterstats import zonal_stats, point_query

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

RASTER = "data/tha_pop_2019_CN_1km_R2025A_UA_v1.tif"

# --- Load vector data ---
subdistricts = gpd.read_file("data/bangkok_subdistricts.shp")
images = gpd.read_file("data/image_locations.shp")

# --- 1. Point query: population at each image location ---
# point_query samples the raster at each point coordinate.
# Returns a list of values in the same order as the GeoDataFrame rows.
pop_values = point_query(images, RASTER, nodata=-99999)
images["population"] = pop_values

valid = images["population"].notna()
print(f"Images with valid population value: {valid.sum()} / {len(images)}")
print(f"Population range at image points: "
      f"{images['population'].min():.1f} - {images['population'].max():.1f}")

# --- 2. Zonal statistics: mean population density per subdistrict ---
# zonal_stats computes stats for each polygon against the raster.
stats = zonal_stats(
    subdistricts,
    RASTER,
    stats=["mean", "max", "count"],
    nodata=-99999,
)

# zonal_stats returns a list of dicts; attach as new columns
subdistricts["pop_mean"] = [s["mean"] for s in stats]
subdistricts["pop_max"]  = [s["max"]  for s in stats]

print("\nMean population density per subdistrict (top 5):")
print(
    subdistricts[["ADM3_EN", "pop_mean"]]
    .dropna()
    .sort_values("pop_mean", ascending=False)
    .head()
)

# --- 3. Visualization: raster + subdistrict outlines ---
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Panel 1: raw raster clipped to Bangkok bounding box
with rasterio.open(RASTER) as src:
    # Get Bangkok extent from subdistricts
    bounds = subdistricts.total_bounds  # [minx, miny, maxx, maxy]
    window = rasterio.windows.from_bounds(*bounds, transform=src.transform)
    data = src.read(1, window=window)
    transform = src.window_transform(window)

    # Mask nodata so it doesn't distort the colour scale
    data = np.where(data == src.nodata, np.nan, data)

    im = axes[0].imshow(
        data,
        cmap="YlOrRd",
        extent=[bounds[0], bounds[2], bounds[1], bounds[3]],
        vmin=0,
        vmax=np.nanpercentile(data, 98),  # clip extreme outliers
    )
    plt.colorbar(im, ax=axes[0], label="Population (persons / km²)", shrink=0.7)

# Overlay subdistrict outlines on the raster
subdistricts.boundary.plot(ax=axes[0], edgecolor="white", linewidth=0.5)
axes[0].set_title("Population density raster\n(1 km resolution, 2019)", fontsize=12)
axes[0].set_axis_off()

# Panel 2: choropleth of zonal mean population per subdistrict
subdistricts.plot(
    ax=axes[1],
    column="pop_mean",
    cmap="YlOrRd",
    legend=True,
    legend_kwds={"label": "Mean population (persons / km²)", "shrink": 0.7},
    missing_kwds={"color": "lightgray", "label": "No data"},
    edgecolor="white",
    linewidth=0.3,
)
axes[1].set_title("Zonal mean population\nper subdistrict", fontsize=12)
axes[1].set_axis_off()

plt.tight_layout()
out_path = f"{OUTPUT_DIR}/raster_analysis.png"
plt.savefig(out_path, dpi=150, bbox_inches="tight")
print(f"\nSaved {out_path}")
plt.show()
