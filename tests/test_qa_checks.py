"""Unit tests for admdongkor_qa geometric and attribute checks."""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon

from admdongkor_qa.checks import (
    check_attribute_consistency,
    find_gaps,
    find_overlapping_pairs,
    summarize_layer,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def _make_sample_gdf() -> gpd.GeoDataFrame:
    p1 = Polygon([(0, 0), (100, 0), (100, 100), (0, 100)])
    # Overlaps p1 by 10 x 100 = 1000 m^2
    p2 = Polygon([(90, 0), (200, 0), (200, 100), (90, 100)])
    return gpd.GeoDataFrame(
        [
            {
                "adm_cd": "11010530",
                "adm_cd2": "1111053000",
                "adm_nm": "서울특별시 종로구 사직동",
                "sido": "11",
                "sidonm": "서울특별시",
                "sgg": "11110",
                "sggnm": "종로구",
                "geometry": p1,
            },
            {
                "adm_cd": "11010540",
                "adm_cd2": "1111054000",
                "adm_nm": "서울특별시 종로구 삼청동",
                "sido": "11",
                "sidonm": "서울특별시",
                "sgg": "11110",
                "sggnm": "종로구",
                "geometry": p2,
            },
        ],
        crs=5179,
    )


def test_summarize_layer_and_overlaps() -> None:
    gdf = _make_sample_gdf()
    summary = summarize_layer(gdf)
    assert summary["features"] == 2
    assert summary["invalid_geometries"] == 0
    assert summary["duplicate_codes"] == 0

    overlaps = find_overlapping_pairs(gdf, min_area_m2=1.0)
    assert len(overlaps) == 1
    assert round(float(overlaps.loc[0, "overlap_m2"]), 1) == 1000.0


def test_attribute_consistency_flags_mismatches() -> None:
    gdf = _make_sample_gdf()
    assert check_attribute_consistency(gdf) == []

    bad = gdf.copy()
    bad.loc[0, "adm_cd2"] = "9999999999"
    issues = check_attribute_consistency(bad)
    codes = {i[0] for i in issues}
    assert "cd2_sgg_mismatch" in codes
    assert "cd2_suffix" in codes


def test_find_gaps_detects_enclosed_hole() -> None:
    # Four rectangles framing a 10x10 interior hole (area = 100 m^2)
    polys = [
        Polygon([(0, 0), (30, 0), (30, 10), (0, 10)]),
        Polygon([(0, 20), (30, 20), (30, 30), (0, 30)]),
        Polygon([(0, 10), (10, 10), (10, 20), (0, 20)]),
        Polygon([(20, 10), (30, 10), (30, 20), (20, 20)]),
    ]
    gdf = gpd.GeoDataFrame(geometry=polys, crs=5179)
    gaps = find_gaps(gdf, min_area_m2=1.0)
    assert len(gaps) == 1
    assert round(float(gaps.loc[0, "area_m2"]), 1) == 100.0


def test_committed_result_artifacts_are_valid() -> None:
    overlaps_csv = REPO_ROOT / "results" / "overlaps.csv"
    missing_geojson = REPO_ROOT / "results" / "missing_piece.geojson"
    assert overlaps_csv.exists()
    assert missing_geojson.exists()

    df = pd.read_csv(overlaps_csv)
    assert len(df) > 0
    gj = json.loads(missing_geojson.read_text(encoding="utf-8"))
    assert gj.get("type") in {"FeatureCollection", "Feature"}
