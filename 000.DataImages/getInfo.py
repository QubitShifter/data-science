import os
import numpy as np
import rasterio
from rasterio.plot import show

fp = r"2019-04-16-00_00_2019-04-16-23_59_Sentinel-2_L2A_Agriculture.tiff"
with rasterio.open(fp) as src:
    print("Bands:", src.count)
    print("Dtype:", src.dtypes)
    print("ColorInterp:", src.colorinterp)   # e.g. (ColorInterp.red, green, blue)
    print("Nodata:", src.nodata)
    print("CRS:", src.crs)
    print("Transform:", src.transform)
    show(src) # quicklook

assert os.path.exists(fp), f"File not found: {fp}"
print("OK:", fp)


with rasterio.open(fp) as src:
    print("Bands:", src.count)
    print("DTypes:", src.dtypes)
    print("CRS:", src.crs)
    print("Transform:", src.transform)
    print("ColorInterp:", src.colorinterp)

    ci = [str(c).lower() for c in src.colorinterp]
    band_map = {}
    for i, c in enumerate(ci, start=1):
        if "red" in c:   band_map["R"] = i
        if "green" in c: band_map["G"] = i
        if "blue" in c:  band_map["B"] = i
    R_i = band_map.get("R", 1)
    G_i = band_map.get("G", 2)
    B_i = band_map.get("B", 3)

    print(f"Using bands → R:{R_i}  G:{G_i}  B:{B_i}")


def to01(a):
        a = a.astype("float32")
        lo = np.nanpercentile(a, 0.5)
        hi = np.nanpercentile(a, 99.5)
        if not np.isfinite(lo): lo = np.nanmin(a)
        if not np.isfinite(hi): hi = np.nanmax(a)
        if hi <= lo:  # safety
            lo, hi = float(np.nanmin(a)), float(np.nanmax(a))
        a = (a - lo) / (hi - lo if hi > lo else 1.0)
        return np.clip(a, 0, 1).astype("float32")

with rasterio.open(fp) as src:
    R = src.read(R_i).astype("float32")
    G = src.read(G_i).astype("float32")
    B = src.read(B_i).astype("float32")
    profile_rgb = src.profile

Rn, Gn, Bn = map(to01, (R, G, B))
print("Scaled R/G/B to 0..1.")

# VARI = (G - R) / (G + R - B)
den = (Gn + Rn - Bn)
vari = np.where(den != 0, (Gn - Rn) / den, np.nan).astype("float32")

# ExG = 2*G - R - B
exg = (2*Gn - Rn - Bn).astype("float32")

print("Computed VARI & ExG.")

t = np.nanpercentile(vari, 65)
veg_mask = (vari > t).astype("uint8")  # 1=vegetation, 0=other

# Quick stats
print(f"Threshold (VARI): {t:.3f}")
print("Vegetation pixels:", int(np.nansum(veg_mask)))
print("Total valid pixels:", int(np.isfinite(vari).sum()))


base, ext = os.path.splitext(fp)
if ext.lower() not in (".tif", ".tiff"):
    ext = ".tif"

# 6a) Save VARI & ExG (2-band float32 GeoTIFF)
profile_vx = profile_rgb.copy()
profile_vx.update(count=2, dtype="float32", nodata=np.nan, compress="LZW")
out_vx = f"{base}_VARI_ExG{ext}"
with rasterio.open(out_vx, "w", **profile_vx) as dst:
    dst.write(vari, 1); dst.set_band_description(1, "VARI")
    dst.write(exg,  2); dst.set_band_description(2, "ExG")
print("Wrote:", out_vx)

# 6b) Save vegetation mask (1-band uint8 GeoTIFF)
profile_mask = profile_rgb.copy()
profile_mask.update(count=1, dtype="uint8", nodata=0, compress="LZW")
out_mask = f"{base}_VEG_MASK{ext}"
with rasterio.open(out_mask, "w", **profile_mask) as dst:
    dst.write(veg_mask, 1)
print("Wrote:", out_mask)

# Cast the original RGB to float32 to keep a single dtype in the stack
R32, G32, B32 = R.astype("float32"), G.astype("float32"), B.astype("float32")

profile_merged = profile_rgb.copy()
profile_merged.update(count=6, dtype="float32", nodata=np.nan, compress="LZW")

out_merged = f"{base}_MERGED{ext}"
with rasterio.open(out_merged, "w", **profile_merged) as dst:
    dst.write(R32, 1); dst.set_band_description(1, "Red")
    dst.write(G32, 2); dst.set_band_description(2, "Green")
    dst.write(B32, 3); dst.set_band_description(3, "Blue")
    dst.write(vari, 4); dst.set_band_description(4, "VARI")
    dst.write(exg,  5); dst.set_band_description(5, "ExG")
    dst.write(veg_mask.astype("float32"), 6); dst.set_band_description(6, "VegMask")

print("Merged file written:", out_merged)