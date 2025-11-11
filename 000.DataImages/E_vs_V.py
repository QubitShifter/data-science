# ===== RGB visible-index pipeline (robust) =====
import os
import numpy as np
import rasterio
import matplotlib.pyplot as plt


fp = r"2019-04-16-00_00_2019-04-16-23_59_Sentinel-2_L2A_Agriculture_MERGED.tiff"
assert os.path.exists(fp), f"File not found: {fp}"
base, ext = os.path.splitext(fp)
if ext.lower() not in (".tif", ".tiff"):
    ext = ".tif"


with rasterio.open(fp) as src:

    bm = {}
    for i, ci in enumerate(src.colorinterp, start=1):
        s = str(ci).lower()
        if "red" in s: bm["R"] = i
        if "green" in s: bm["G"] = i
        if "blue" in s: bm["B"] = i
    R_i, G_i, B_i = bm.get("R",1), bm.get("G",2), bm.get("B",3)

    R_raw = src.read(R_i)
    G_raw = src.read(G_i)
    B_raw = src.read(B_i)
    profile_rgb = src.profile

def scale01(a):
    a = a.astype("float32")
    mx = float(np.nanmax(a))
    if mx <= 2.0:      # already 0..1
        return a
    elif mx <= 255.0:  # 8-bit
        return a / 255.0
    else:              # likely Sentinel-2 reflectance 0..10000
        return a / 10000.0

R = scale01(R_raw)
G = scale01(G_raw)
B = scale01(B_raw)

# ---- print band ranges (requested) ----
print("R range:", float(np.nanmin(R)), float(np.nanmax(R)))
print("G range:", float(np.nanmin(G)), float(np.nanmax(G)))
print("B range:", float(np.nanmin(B)), float(np.nanmax(B)))

# ---- 2) Compute indices (robust) ----
eps = 1e-6
den = G + R - B
# diagnostics
p = np.nanpercentile(den, [0.01, 1, 10, 50, 90, 99, 99.9])
print("den (G+R-B) percentiles:", p)
print("fraction |den| < 1e-6:", float(np.mean(np.abs(den) < 1e-6)))

# Stabilized VARI (clip to [-1,1] to avoid blow-ups on display RGB)
VARI = (G - R) / np.where(np.abs(den) < eps, np.nan, den)
VARI = np.clip(VARI, -1.0, 1.0).astype("float32")

# Other visible indices (more stable on RGB composites)
ExG  = (2*G - R - B).astype("float32")
GLI  = ((2*G - R - B) / (2*G + R + B + eps)).astype("float32")
nExG = ((2*G - R - B) / (R + G + B + eps)).astype("float32")

print("VARI range:", float(np.nanmin(VARI)), "→", float(np.nanmax(VARI)))
print("ExG  range:", float(np.nanmin(ExG)),  "→", float(np.nanmax(ExG)))
print("GLI  range:", float(np.nanmin(GLI)),  "→", float(np.nanmax(GLI)))
print("nExG range:", float(np.nanmin(nExG)), "→", float(np.nanmax(nExG)))

# ---- 3) Veg mask (Otsu on nExG by default) ----
def otsu_threshold(arr, nbins=256):
    x = arr[np.isfinite(arr)]
    if x.size == 0: return np.nan
    hist, edges = np.histogram(x, bins=nbins)
    p = hist.astype("float64"); p /= p.sum() if p.sum() else 1.0
    omega = np.cumsum(p)
    centers = (edges[:-1] + edges[1:]) / 2.0
    mu = np.cumsum(p * centers)
    mu_t = mu[-1]
    sigma_b2 = (mu_t * omega - mu)**2 / (omega * (1 - omega) + 1e-12)
    k = int(np.nanargmax(sigma_b2))
    return float((edges[k] + edges[k+1]) / 2.0)

t_nexg = otsu_threshold(nExG)
veg_mask = (nExG > t_nexg).astype("uint8")
print(f"nExG Otsu threshold: {t_nexg:.3f}")
valid = np.isfinite(nExG)
print("Vegetation pixel share:",
      f"{100.0 * np.count_nonzero(veg_mask[valid]) / valid.sum():.1f}%")

# ---- 4) Save outputs ----
# 4a) indices stack
profile_idx = profile_rgb.copy()
profile_idx.update(count=4, dtype="float32", nodata=np.nan, compress="LZW")
out_idx = f"{base}_VIS_INDICES{ext}"
with rasterio.open(out_idx, "w", **profile_idx) as dst:
    dst.write(VARI, 1); dst.set_band_description(1, "VARI")
    dst.write(ExG,  2); dst.set_band_description(2, "ExG")
    dst.write(GLI,  3); dst.set_band_description(3, "GLI")
    dst.write(nExG, 4); dst.set_band_description(4, "nExG")

# 4b) mask
profile_mask = profile_rgb.copy()
profile_mask.update(count=1, dtype="uint8", nodata=0, compress="LZW")
out_mask = f"{base}_VEG_MASK{ext}"
with rasterio.open(out_mask, "w", **profile_mask) as dst:
    dst.write(veg_mask, 1)

# 4c) merged RGB + indices + mask (all float32)
profile_merged = profile_rgb.copy()
profile_merged.update(count=8, dtype="float32", nodata=np.nan, compress="LZW")
out_merged = f"{base}_MERGED_VIS{ext}"
with rasterio.open(out_merged, "w", **profile_merged) as dst:
    dst.write(R.astype("float32"), 1); dst.set_band_description(1, "Red")
    dst.write(G.astype("float32"), 2); dst.set_band_description(2, "Green")
    dst.write(B.astype("float32"), 3); dst.set_band_description(3, "Blue")
    dst.write(VARI, 4);                dst.set_band_description(4, "VARI")
    dst.write(ExG,  5);                dst.set_band_description(5, "ExG")
    dst.write(GLI,  6);                dst.set_band_description(6, "GLI")
    dst.write(nExG, 7);                dst.set_band_description(7, "nExG")
    dst.write(veg_mask.astype("float32"), 8); dst.set_band_description(8, "VegMask")

print("Saved:", out_idx)
print("Saved:", out_mask)
print("Saved:", out_merged)


print("nExG percentiles:", np.nanpercentile(nExG, [1,5,25,50,75,90,95,99]))
print("VARI percentiles:", np.nanpercentile(VARI, [1,5,25,50,75,90,95,99]))

# ---- 5) Plots ----
plt.figure(figsize=(10,5))
plt.hist(VARI[np.isfinite(VARI)], bins=120, alpha=0.6, density=True, label="VARI")
plt.hist(nExG[np.isfinite(nExG)], bins=120, alpha=0.6, density=True, label="nExG")
plt.axvline(t_nexg, linestyle="--", linewidth=2, label=f"nExG Otsu {t_nexg:.2f}")
plt.title("VARI vs nExG — Overlaid histograms"); plt.xlabel("Index value"); plt.ylabel("Density")
plt.legend(); plt.grid(alpha=0.3); plt.tight_layout(); plt.show()

plt.figure(figsize=(6,5))
valid2 = np.isfinite(VARI) & np.isfinite(nExG)
hb = plt.hexbin(VARI[valid2], nExG[valid2], gridsize=80, mincnt=5)
plt.colorbar(hb, label="Pixel count")
plt.axhline(t_nexg, linestyle="--"); plt.xlabel("VARI"); plt.ylabel("nExG")
plt.title("VARI vs nExG — density"); plt.tight_layout(); plt.show()
