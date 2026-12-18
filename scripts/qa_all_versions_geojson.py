import sys, glob, os, geopandas as gpd, shapely, pandas as pd
from shapely.validation import explain_validity
root=sys.argv[1]
rows=[]
for d in sorted(glob.glob(f"{root}/ver*")):
    f=glob.glob(f"{d}/*.geojson")
    if not f: continue
    g=gpd.read_file(f[0]); v=os.path.basename(d)[3:]
    if "adm_nm" not in g: print("NOCOL", v, os.path.basename(f[0]), g.columns.tolist()); g=g.rename(columns={c:"adm_nm" for c in g.columns if c.lower() in ("adm_nm","adm_nm ")})
    if "adm_nm" not in g: continue
    inv=g[~g.is_valid]
    cd2 = "adm_cd2" if "adm_cd2" in g else None
    dup_cd2 = int(g[cd2].duplicated().sum()) if cd2 else -1
    dup_nm = int(g.adm_nm.duplicated().sum())
    rows.append((v,len(g),len(inv),dup_cd2,dup_nm, int(g.geometry.is_empty.sum())))
    for _,r in inv.iterrows(): print("INVALID", v, r.get("adm_cd2"), r.adm_nm, explain_validity(r.geometry)[:90])
    if dup_cd2>0: print("DUPCD2", v, g[g[cd2].duplicated(keep=False)][["adm_nm",cd2]].values.tolist())
    if dup_nm>0: print("DUPNM", v, g[g.adm_nm.duplicated(keep=False)][["adm_nm"]+([cd2] if cd2 else [])].values.tolist()[:10])
print(pd.DataFrame(rows,columns=["ver","n","invalid","dup_cd2","dup_nm","empty"]).to_string())
