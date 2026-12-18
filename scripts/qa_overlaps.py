import os, sys, geopandas as gpd, shapely, numpy as np, pandas as pd
g = gpd.read_parquet(sys.argv[1]).to_crs(5179)
geoms = g.geometry.values
print(g[g.geom_type=="Polygon"][["adm_nm","adm_cd2"]].to_string())
tree = shapely.STRtree(geoms)
l, r = tree.query(geoms, predicate="intersects")
m = l < r
l, r = l[m], r[m]
inter = shapely.intersection(geoms[l], geoms[r])
area = shapely.area(inter)
df = pd.DataFrame({"a": g.adm_nm.values[l], "a_cd": g.adm_cd2.values[l], "b": g.adm_nm.values[r], "b_cd": g.adm_cd2.values[r], "overlap_m2": area})
df = df[df.overlap_m2 > 1].sort_values("overlap_m2", ascending=False)
print("pairs intersecting", int(m.sum()), "pairs with overlap >1 m2:", len(df), "> 100 m2:", int((df.overlap_m2>100).sum()), "> 10000 m2:", int((df.overlap_m2>1e4).sum()))
print(df.head(40).to_string())
df.to_csv(os.path.join(sys.argv[2] if len(sys.argv) > 2 else ".", "overlaps.csv"), index=False)
# per-feature area share
