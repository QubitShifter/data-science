import os
import math
import numpy as np
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt
from rasterio.warp import calculate_default_transform, reproject, Resampling

fp = r"2019-04-16-00_00_2019-04-16-23_59_Sentinel-2_L2A_Agriculture_MERGED.tiff"
with rasterio.open(fp, "r+") as src:
    print("Bands:", src.count)
    print("Dtype:", src.dtypes)
    print("CRS:", src.crs)
    print("Bounds:", src.bounds)
    print("Res:", src.res)
    print("Transform:", src.transform)


    names = ["Red","Green","Blue","VARI","ExG","VegMask"]
    for i, name in enumerate(names, start=1):
        src.set_band_description(i, name)

def robust_stretch(a, lo=2, hi=98):
    lo_v, hi_v = np.nanpercentile(a, [lo, hi])
    a = np.clip((a - lo_v) / (hi_v - lo_v if hi_v > lo_v else 1), 0, 1)
    return a

with rasterio.open(fp) as src:
    R = src.read(1).astype("float32")
    G = src.read(2).astype("float32")
    B = src.read(3).astype("float32")
    VARI = src.read(4)
    ExG  = src.read(5)
    Mask = src.read(6)

rgb = np.dstack([robust_stretch(R), robust_stretch(G), robust_stretch(B)])

plt.figure(figsize=(8,6))
plt.imshow(rgb)
plt.title("RGB image")
plt.axis("off")
plt.show()

plt.figure(figsize=(8,6))
plt.imshow(VARI, cmap="viridis")
plt.colorbar(label="VARI")
plt.title("VARI")
plt.axis("off")
plt.show()

plt.figure(figsize=(8,6))
plt.imshow(ExG, cmap="viridis")
plt.colorbar(label="ExG")
plt.title("ExG")
plt.axis("off")
plt.show()

plt.figure(figsize=(8,6))
plt.imshow(Mask > 0.5, cmap="gray")
plt.title("Vegetation mask")
plt.axis("off")
plt.show()


def stats(name, a):
    arr = a[np.isfinite(a)]
    print(f"{name}: min={arr.min():.4f}  p5={np.percentile(arr,5):.4f}  "
          f"median={np.median(arr):.4f}  p95={np.percentile(arr,95):.4f}  max={arr.max():.4f}")

for nm, arr in [("Red",R),("Green",G),("Blue",B),("VARI",VARI),("ExG",ExG)]:
    stats(nm, arr)

# Veg share (% of valid pixels)
valid = np.isfinite(VARI)
veg = (Mask > 0.5) & valid
veg_pct = 100 * veg.sum() / valid.sum()
print(f"\nVegetation pixel share: {veg_pct:.1f}%")


#Summary stats & histograms

# Histos
plt.figure(figsize=(10,5))
plt.hist(VARI[np.isfinite(VARI)], bins=80, alpha=0.7)
plt.title("VARI histogram")
plt.xlabel("VARI"); plt.ylabel("Count")
plt.show()

plt.figure(figsize=(10,5))
plt.hist(ExG[np.isfinite(ExG)], bins=80, alpha=0.7)
plt.title("ExG histogram")
plt.xlabel("ExG"); plt.ylabel("Count")
plt.show()

#Vegetation area (hectares)

def utm_epsg_from_bounds(bounds, src_crs):
    # approximate: use image centroid
    lon = (bounds.left + bounds.right) / 2
    lat = (bounds.top + bounds.bottom) / 2
    zone = int((lon + 180) // 6) + 1
    north = lat >= 0
    return f"EPSG:{32600 + zone if north else 32700 + zone}"

with rasterio.open(fp) as src:
    src_bounds = src.bounds
    src_crs = src.crs
    utm_epsg = utm_epsg_from_bounds(src_bounds, src_crs)
    print("Target UTM:", utm_epsg)

    # Reproject VegMask (band 6) to UTM
    mask = src.read(6)  # float32 0/1
    transform, width, height = calculate_default_transform(
        src_crs, utm_epsg, src.width, src.height, *src.bounds, dst_width=None, dst_height=None
    )
    dst = np.zeros((height, width), dtype=np.float32)
    reproject(
        source=mask,
        destination=dst,
        src_transform=src.transform,
        src_crs=src_crs,
        dst_transform=transform,
        dst_crs=utm_epsg,
        resampling=Resampling.nearest  # keep mask discrete
    )

    # Pixel area in m^2 from transform scale
    px_w = abs(transform.a)     # x scale
    px_h = abs(transform.e)     # y scale
    px_area_m2 = px_w * px_h

    veg_pixels = (dst > 0.5).sum()
    veg_area_m2 = veg_pixels * px_area_m2
    veg_area_ha = veg_area_m2 / 10_000.0

print(f"Vegetation area ≈ {veg_area_ha:,.2f} ha  (pixels: {veg_pixels}, pixel_area: {px_area_m2:.2f} m²)")

out_png_rgb  = fp.replace(".tiff", "_RGB.png").replace(".tif", "_RGB.png")
out_png_vari = fp.replace(".tiff", "_VARI.png").replace(".tif", "_VARI.png")
out_png_mask = fp.replace(".tiff", "_VEGMASK.png").replace(".tif", "_VEGMASK.png")

plt.imsave(out_png_rgb,  np.clip(rgb,0,1))
plt.imsave(out_png_vari, VARI, cmap="viridis")
plt.imsave(out_png_mask, (Mask>0.5).astype(float), cmap="gray")
print("Saved:", os.path.basename(out_png_rgb), os.path.basename(out_png_vari), os.path.basename(out_png_mask))