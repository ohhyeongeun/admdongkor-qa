"""Core geometric and attribute QA routines for admdongkor layers."""

from __future__ import annotations

from typing import Any

import geopandas as gpd
import pandas as pd
import shapely


def summarize_layer(gdf: gpd.GeoDataFrame, code_col: str = "adm_cd2") -> dict[str, int]:
    """Return high-level validity, emptiness, and duplicate counts for a GeoDataFrame."""
    dup_count = int(gdf[code_col].duplicated().sum()) if code_col in gdf.columns else -1
    return {
        "features": len(gdf),
        "invalid_geometries": int((~gdf.is_valid).sum()),
        "empty_geometries": int(gdf.geometry.is_empty.sum()),
        "null_geometries": int(gdf.geometry.isna().sum()),
        "duplicate_codes": dup_count,
    }


def check_attribute_consistency(gdf: gpd.GeoDataFrame) -> list[tuple[str, str, str]]:
    """Validate Korean administrative code hierarchy and naming consistency."""
    issues: list[tuple[str, str, str]] = []
    for _, row in gdf.iterrows():
        adm_cd2 = str(row.get("adm_cd2", ""))
        adm_cd = str(row.get("adm_cd", ""))
        adm_nm = str(row.get("adm_nm", ""))
        sgg = str(row.get("sgg", ""))
        sido = str(row.get("sido", ""))
        sidonm = str(row.get("sidonm", ""))
        sggnm = str(row.get("sggnm", ""))

        if sgg and not adm_cd2.startswith(sgg):
            issues.append(("cd2_sgg_mismatch", adm_nm, adm_cd2))
        if sido and sgg and not sgg.startswith(sido):
            issues.append(("sgg_sido_mismatch", adm_nm, sgg))
        if sidonm and sggnm and not adm_nm.startswith(f"{sidonm} {sggnm} "):
            issues.append(("name_prefix_mismatch", adm_nm, adm_cd2))
        if len(adm_cd2) != 10 or len(adm_cd) != 8 or not adm_cd2.isdigit():
            issues.append(("code_length_or_format", adm_nm, adm_cd2))
        elif not adm_cd2.endswith("00"):
            issues.append(("cd2_suffix", adm_nm, adm_cd2))
    return issues


def find_overlapping_pairs(
    gdf: gpd.GeoDataFrame,
    *,
    min_area_m2: float = 1.0,
    name_col: str = "adm_nm",
    code_col: str = "adm_cd2",
) -> pd.DataFrame:
    """Detect pairwise polygon overlaps exceeding min_area_m2 in projected CRS."""
    work = gdf.to_crs(5179) if gdf.crs and gdf.crs.to_epsg() != 5179 else gdf
    geoms = work.geometry.values
    if len(geoms) < 2:
        return pd.DataFrame(columns=["a", "a_cd", "b", "b_cd", "overlap_m2"])

    tree = shapely.STRtree(geoms)
    left, right = tree.query(geoms, predicate="intersects")
    mask = left < right
    left, right = left[mask], right[mask]
    if len(left) == 0:
        return pd.DataFrame(columns=["a", "a_cd", "b", "b_cd", "overlap_m2"])

    inter = shapely.intersection(geoms[left], geoms[right])
    areas = shapely.area(inter)
    df = pd.DataFrame(
        {
            "a": work[name_col].values[left],
            "a_cd": work[code_col].values[left],
            "b": work[name_col].values[right],
            "b_cd": work[code_col].values[right],
            "overlap_m2": areas,
        }
    )
    return (
        df[df["overlap_m2"] > min_area_m2]
        .sort_values("overlap_m2", ascending=False)
        .reset_index(drop=True)
    )


def find_gaps(
    gdf: gpd.GeoDataFrame,
    *,
    min_area_m2: float = 1.0,
    grid_size: float = 0.01,
) -> gpd.GeoDataFrame:
    """Find interior holes (gaps) enclosed by the union of all polygons."""
    work = gdf.to_crs(5179) if gdf.crs and gdf.crs.to_epsg() != 5179 else gdf
    unioned = shapely.union_all(work.geometry.values, grid_size=grid_size)
    parts: list[Any] = list(getattr(unioned, "geoms", [unioned]))
    holes = [shapely.Polygon(ring) for part in parts for ring in getattr(part, "interiors", ())]
    if not holes:
        return gpd.GeoDataFrame({"area_m2": pd.Series(dtype=float)}, geometry=[], crs=5179)
    hg = gpd.GeoDataFrame(geometry=holes, crs=5179)
    hg["area_m2"] = hg.area
    return (
        hg[hg["area_m2"] > min_area_m2]
        .sort_values("area_m2", ascending=False)
        .reset_index(drop=True)
    )
