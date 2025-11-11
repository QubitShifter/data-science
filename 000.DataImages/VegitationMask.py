# --- One-shot VARI/ExG + vegetation mask from an RGB GeoTIFF ---
import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from pathlib import Path

# 1) Point this to your ORIGINAL RGB GeoTIFF
fp = Path(r"D:\git\python\DataScience\000.DataImages\2019-04-16-00_00_2019-04-16-23_59_Sentinel-2_L2A_Agriculture.tiff")

# 2) Output paths (auto from input)
base = fp.with_suffix("")  # drop extension
out_vari_exg = base.with_name(base.name + "_VARI_ExG").with_suffix(".tif")
out_mask     = base.with_name(base.name + "_VEG_MASK").with_suffix(".tif")

with rasterio.open(fp) as src:
    # Sanity info
    print("Bands:", src.count, "CRS:", src.crs, "Dtypes:", src.dtypes, "ColorInterp:", src.colorinterp)

    # --- Figure out band order (prefer metadata; fallback to 1=R,2=G,3=B) ---
    ci = src.colorinterp
    if len(ci) >= 3 and all(c in ci for c in (ColorInterp.red, ColorInterp.green, ColorInterp.blue)):
        bR = ci.index(ColorInterp.red)   + 1
        bG = ci.index(ColorInterp.green) + 1
        bB = ci.index(ColorInterp.blue)  + 1
    else:
        # Fallback assumption
        bR, bG, bB = 1, 2, 3

    R = src.read(bR).astype("float32")
    G = src.read(bG).astype("float32")
    B = src.read(bB).astype("float32")

    # --- Optional: normalize roughly to 0..1 for index stability ---
    def to01(a):
        # robust upper clip to avoid bright outliers
        mx = np.nanpercentile(a, 99.5)
        if mx <= 0 or not np.isfinite(mx): mx = a.max() if a.max() > 0 else 1.0
        return np.clip(a / mx, 0, 1)

    Rn, Gn, Bn = map(to01, (R, G, B))

    # --- Indices that work with RGB only ---
    denom = (Gn + Rn - Bn)
    vari = np.where(denom != 0, (Gn - Rn) / denom, np.nan).astype("float32")  # Visible Atmospherically Resistant Index
    exg  = (2*Gn - Rn - Bn).astype("float32")                                 # Excess Green

    # --- Save VARI & ExG as a 2-band float32 GeoTIFF ---
    prof = src.profile.copy()
    prof.update(count=2, dtype="float32", nodata=np.nan, compress="LZW")
    with rasterio.open(out_vari_exg, "w", **prof) as dst:
        dst.write(vari, 1); dst.set_band_description(1, "VARI")
        dst.write(exg,  2); dst.set_band_description(2, "ExG")

print("Wrote indices:", out_vari_exg)

# --- Build a simple vegetation mask from VARI ---
with rasterio.open(out_vari_exg) as src:
    vari = src.read(1)

# Percentile-based threshold (tune 55–75 depending on scene)
t = np.nanpercentile(vari, 60)
veg_mask = (vari > t).astype("uint8")  # 1=vegetation, 0=non-veg

# Write mask, keeping georeferencing from original image
with rasterio.open(fp) as ref:
    mprof = ref.profile.copy()
mprof.update(count=1, dtype="uint8", nodata=0, compress="LZW")
with rasterio.open(out_mask, "w", **mprof) as dst:
    dst.write(veg_mask, 1)

print("Vegetation mask saved:", out_mask)
