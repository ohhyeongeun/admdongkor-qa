"""Reproduce the admdongkor data-quality findings.

Usage: python check_admdongkor.py /path/to/admdongkor   (a clone of github.com/vuski/admdongkor)
Needs geopandas >= 1.0 and pyarrow.
"""
import glob, os, sys
import geopandas as gpd
import shapely

root = sys.argv[1]

def geojson(v):
    return gpd.read_file(glob.glob(f"{root}/ver{v}/HangJeongDong_*.geojson")[0])

def parquet(level, v, light=False):
    sub = "simplified/" if light else ""
    suffix = "_light" if light else ""
    return gpd.read_parquet(f"{root}/parquet/{sub}{level}_{v}{suffix}.parquet")

print("== 1. ver20191231: adm_cd2 2826051500 (검암경서동) appears twice")
g = geojson("20191231").to_crs(5179)
dup = g[g.adm_cd2 == "2826051500"]
print(dup.assign(km2=(dup.area / 1e6).round(3))[["adm_nm", "adm_cd2", "km2"]].to_string(index=False))
piece = dup.loc[dup.area.idxmin()].geometry
print("   small part bounds (EPSG:4326):", gpd.GeoSeries([piece], crs=5179).to_crs(4326).total_bounds.round(5))

print("\n== 2. that 0.46 km2 part is covered up to ver20191231 and by nothing from ver20200101 on")
for v in ["20191001", "20191231", "20200101", "20231231", "20261001"]:
    gv = geojson(v).to_crs(5179)
    cov = shapely.area(shapely.intersection(gv.geometry.values, piece)).sum() / piece.area
    pq = parquet("emd", v)
    cov_pq = shapely.area(shapely.intersection(pq.geometry.values, piece)).sum() / piece.area
    print(f"   {v}: geojson covered {cov:.3f}, parquet covered {cov_pq:.3f}")
latest = geojson("20261001").to_crs(5179)
print("   nearest polygon in ver20261001 is", round(float(latest.distance(piece).min())), "m away")

print("\n== 3. duplicate codes in the parquet files")
for level, code in [("emd", "emdcd"), ("sgg", "sggcd")]:
    for f in sorted(glob.glob(f"{root}/parquet/{level}_*.parquet")):
        p = gpd.read_parquet(f)
        d = p[p[code].duplicated(keep=False)]
        if len(d):
            name = "emdnm" if level == "emd" else "sggnm"
            print("  ", os.path.basename(f), d[[code, name]].values.tolist())

print("\n== 4. ver20261001 (latest) summary")
lt = latest
print("   features", len(lt), "invalid", int((~lt.is_valid).sum()),
      "dup adm_cd2", int(lt.adm_cd2.duplicated().sum()), "dup adm_cd", int(lt.adm_cd.duplicated().sum()))
geoms = lt.geometry.values
l, r = shapely.STRtree(geoms).query(geoms, predicate="intersects")
m = l < r
ov = shapely.area(shapely.intersection(geoms[l[m]], geoms[r[m]]))
print("   overlapping pairs > 1 m2:", int((ov > 1).sum()), " largest overlap m2:", round(float(ov.max()), 1))
