import os, sys, json, collections
import geopandas as gpd, numpy as np, shapely
from shapely.validation import explain_validity
path = sys.argv[1]
g = gpd.read_file(path)
print("rows", len(g), "crs", g.crs, "cols", list(g.columns))
print(g.geom_type.value_counts().to_dict())
# duplicates
for c in ["adm_cd","adm_cd2","adm_nm"]:
    d = g[g[c].duplicated(keep=False)]
    print("dup", c, len(d)); 
    if len(d): print(d[["adm_nm","adm_cd","adm_cd2"]].to_string())
# null/empty
print("empty geom", int(g.geometry.is_empty.sum()), "null", int(g.geometry.isna().sum()))
# validity
inv = g[~g.is_valid]
print("invalid", len(inv))
for _, r in inv.iterrows():
    print("  ", r.adm_cd2, r.adm_nm, explain_validity(r.geometry)[:120])
# attr consistency
bad=[]
for _, r in g.iterrows():
    if not r.adm_cd2.startswith(r.sgg): bad.append(("cd2!sgg",r.adm_nm,r.adm_cd2,r.sgg))
    if not r.sgg.startswith(r.sido): bad.append(("sgg!sido",r.adm_nm,r.sgg,r.sido))
    exp = f"{r.sidonm} {r.sggnm} "
    if not r.adm_nm.startswith(exp): bad.append(("name",r.adm_nm,r.sidonm,r.sggnm))
    if len(r.adm_cd2)!=10 or len(r.adm_cd)!=8 or not r.adm_cd2.isdigit(): bad.append(("len",r.adm_nm,r.adm_cd,r.adm_cd2))
    if r.adm_cd2[-2:]!="00": bad.append(("cd2 suffix",r.adm_nm,r.adm_cd2))
print("attr issues", len(bad)); [print("  ",b) for b in bad[:60]]
# sido/sgg name-code consistency
for k,v in [("sido","sidonm"),("sgg","sggnm")]:
    m = g.groupby(k)[v].nunique(); print(k,"codes with >1 name:", m[m>1].to_dict())
    m = g.groupby(v)[k].nunique(); print(v,"names with >1 code:", m[m>1].to_dict())
g.to_parquet(os.path.join(sys.argv[2] if len(sys.argv) > 2 else ".", "latest.parquet"))
