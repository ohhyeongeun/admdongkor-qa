import os, sys, geopandas as gpd, shapely, pandas as pd
g = gpd.read_parquet(sys.argv[1]).to_crs(5179)
u = shapely.union_all(g.geometry.values, grid_size=0.01)
holes = []
for p in getattr(u, "geoms", [u]):
    for ring in p.interiors:
        h = shapely.Polygon(ring)
        holes.append(h)
hg = gpd.GeoDataFrame(geometry=holes, crs=5179)
hg["area_m2"] = hg.area
hg = hg[hg.area_m2 > 1].sort_values("area_m2", ascending=False)
# neighbours of each hole
sj = gpd.sjoin(hg, g[["adm_nm","adm_cd2","geometry"]], predicate="touches", how="left")
nb = sj.groupby(level=0)["adm_nm"].apply(lambda s: ", ".join(sorted(set(map(str,s)))))
hg["neighbours"] = nb
c = hg.geometry.centroid.to_crs(4326)
hg["lon"], hg["lat"] = c.x.round(5), c.y.round(5)
print("holes >1 m2:", len(hg), ">100:", int((hg.area_m2>100).sum()), ">10000:", int((hg.area_m2>1e4).sum()))
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
print(hg.drop(columns="geometry").head(40).to_string())
hg.to_file(os.path.join(sys.argv[2] if len(sys.argv) > 2 else ".", "gaps.geojson"), driver="GeoJSON")
