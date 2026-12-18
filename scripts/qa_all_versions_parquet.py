import sys, glob, os, geopandas as gpd, pandas as pd
from shapely.validation import explain_validity
root=sys.argv[1]; rows=[]
for sub in ["", "simplified/"]:
  for f in sorted(glob.glob(f"{root}/parquet/{sub}*.parquet")):
    g=gpd.read_parquet(f); name=os.path.basename(f)
    inv=g[~g.is_valid]; code=[c for c in ("emdcd","sggcd","sidocd") if c in g][0]
    dup=int(g[code].duplicated().sum()); empty=int(g.geometry.is_empty.sum()|0) if len(g) else 0
    if len(inv) or dup or empty:
        rows.append((sub+name,len(g),len(inv),dup,int(g.geometry.is_empty.sum())))
        for _,r in inv.iterrows(): print("INVALID", sub+name, r[code], r.get("emdnm", r.get("sggnm", r.get("sidonm"))), explain_validity(r.geometry)[:80])
        if dup: print("DUP", sub+name, g[g[code].duplicated(keep=False)][[code]+[c for c in ("emdnm","sggnm") if c in g]].values.tolist())
print(pd.DataFrame(rows,columns=["file","n","invalid","dup","empty"]).to_string())
