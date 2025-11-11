import numpy as np
import rasterio

fp = r"2019-04-16-00_00_2019-04-16-23_59_Sentinel-2_L2A_Agriculture.tiff"

with rasterio.open(fp) as src:
    R = src.read(1).astype("float32")
    G = src.read(2).astype("float32")
    B = src.read(3).astype("float32")

    # If values look like 0–255 or 0–10000, scale to 0–1 (optional but helps)
    # Heuristic scaling:
    def to01(a):
        mx = np.nanpercentile(a, 99.5)
        return np.clip(a / (mx if mx>0 else 1), 0, 1)
    Rn, Gn, Bn = map(to01, (R, G, B))

    # VARI and ExG
    denom = (Gn + Rn - Bn)
    vari = np.where(denom != 0, (Gn - Rn) / denom, np.nan).astype("float32")
    exg  = (2*Gn - Rn - Bn).astype("float32")

    profile = src.profile
    profile.update(count=2, dtype="float32", nodata=np.nan, compress="LZW")
    out = fp.replace(".tiff", "_VARI_ExG.tif")
    with rasterio.open(out, "w", **profile) as dst:
        dst.write(vari, 1)
        dst.set_band_description(1, "VARI")
        dst.write(exg, 2)
        dst.set_band_description(2, "ExG")

print("Wrote:", out)