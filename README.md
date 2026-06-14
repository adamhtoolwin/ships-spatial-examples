# Spatial Examples

Four self-contained scripts demonstrating the core spatial operations used in geospatial analysis. Scripts are numbered and must be run in order, as later scripts depend on outputs from earlier ones.

## Setup

```bash
# Clone the repository
git clone git@github.com:adamhtoolwin/ships-spatial-examples.git
cd ships-spatial-examples

# Or via HTTPS
git clone https://github.com/adamhtoolwin/ships-spatial-examples.git
cd ships-spatial-examples
```

All commands below should be run from this directory - `ships-spatial-examples`.

```bash
# Create a virtual environment - assuming Python 3.10+ is installed
python -m venv .venv # OR
python3 -m venv .venv

# Activate it
source .venv/bin/activate       # macOS / Linux
.venv\Scripts\activate          # Windows

# Install dependencies
pip install -r requirements.txt
```

## Data

All input data lives in `data/`:

| File | Description |
|------|-------------|
| `data/bangkok_subdistricts.shp` | Bangkok subdistrict polygons (EPSG:4326) |
| `data/image_locations.shp` | Street-level image point locations with `filename` and `season` attributes |
| `data/tha_pop_2019_CN_1km_R2025A_UA_v1.tif` | Thailand population density raster, 1 km resolution, 2019 (Worldpop) |

## Scripts

### 01 - Spatial join

```bash
python 01_spatial_join.py
```

Assigns each image point to its containing subdistrict polygon using `geopandas.sjoin`. Reprojects the images layer if its CRS does not match the subdistricts layer.

**Output:** `output/images_with_subdistrict.shp` - image points with `ADM3_PCODE` and `ADM3_EN` columns appended.

---

### 02 - Spatial aggregation

```bash
python 02_spatial_aggregation.py
```

Counts images per subdistrict, split by season (wet/dry). Merges counts back onto the polygon layer so subdistricts with zero images are retained.

Depends on: `output/images_with_subdistrict.shp` (from script 01).

**Output:** `output/subdistricts_image_counts.shp` - subdistrict polygons with `image_count`, `count_dry`, and `count_wet` columns.

---

### 03 - Vector visualization

```bash
python 03_vector_visualization.py
```

Produces a two-panel map:
- Left: choropleth of log-transformed image count per subdistrict.
- Right: 2000-point sample of image locations coloured by season (wet = blue, dry = orange).

Depends on: `output/subdistricts_image_counts.shp` (from script 02).

**Output:** `output/vector_visualization.png`

---

### 04 - Raster analysis

```bash
python 04_raster_analysis.py
```

> Note: This script might take a while to run due to the large number of image points.

Extracts population values from the 1 km raster at each image point (`rasterstats.point_query`), then computes zonal statistics (mean, max) per subdistrict polygon (`rasterstats.zonal_stats`). Produces a two-panel map comparing the raw raster to the subdistrict-level zonal means.

**Output:** `output/raster_analysis.png`, population columns added to the in-memory subdistricts GeoDataFrame (not saved to disk).

---

## Output summary

After running all four scripts, the `output/` directory will contain:

```
output/
  images_with_subdistrict.shp   # image points + subdistrict attributes
  subdistricts_image_counts.shp # subdistrict polygons + image counts
  vector_visualization.png      # choropleth + point map
  raster_analysis.png           # raster + zonal stats map
```
