"""
03_vector_visualization.py

Vector visualization: choropleth map of image counts per subdistrict,
with a sample of image points overlaid.
Depends on the output of 02_spatial_aggregation.py.
"""

import os
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Load data ---
counts_gdf = gpd.read_file("output/subdistricts_image_counts.shp")
images = gpd.read_file("data/image_locations.shp")

# Sample a small subset of points so the map isn't overcrowded
sample = images.sample(n=2000, random_state=42)

# --- Figure with two panels ---
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Panel 1: Choropleth - image count per subdistrict.
# Log-transform the count before mapping colours so that the many
# zero-image subdistricts don't wash out variation in high-count ones.
import numpy as np
counts_gdf["log_count"] = np.log1p(counts_gdf["image_count"])

counts_gdf.plot(
    ax=axes[0],
    column="log_count",
    cmap="YlOrRd",
    legend=True,
    legend_kwds={"label": "log(1 + image count)", "shrink": 0.7},
    edgecolor="white",
    linewidth=0.3,
)
axes[0].set_title("Image count per subdistrict\n(quantile classes)", fontsize=12)
axes[0].set_axis_off()

# Panel 2: Points by season overlaid on subdistrict boundaries
wet_pts  = sample[sample["season"] == "wet"]
dry_pts  = sample[sample["season"] == "dry"]

# Draw polygon outlines as a neutral base
counts_gdf.plot(ax=axes[1], color="whitesmoke", edgecolor="gray", linewidth=0.4)

# Overlay points using matplotlib scatter to avoid geopandas aspect-ratio issues.
# .geometry.x / .y extract the coordinate arrays directly from the geometry column.
axes[1].scatter(wet_pts.geometry.x, wet_pts.geometry.y,
                s=1.5, color="steelblue", alpha=0.6)
axes[1].scatter(dry_pts.geometry.x, dry_pts.geometry.y,
                s=1.5, color="darkorange", alpha=0.6)

axes[1].set_title("Image locations by season\n(2 000-point sample)", fontsize=12)
axes[1].set_axis_off()
axes[1].legend(
    handles=[
        mpatches.Patch(color="steelblue",  label="Wet season"),
        mpatches.Patch(color="darkorange", label="Dry season"),
    ],
    loc="lower left",
)

plt.tight_layout()
out_path = f"{OUTPUT_DIR}/vector_visualization.png"
plt.savefig(out_path, dpi=150, bbox_inches="tight")
print(f"Saved {out_path}")
plt.show()
