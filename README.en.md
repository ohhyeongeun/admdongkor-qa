[한국어](README.md) | [English](README.en.md) | [简体中文](README.zh.md)

# admdongkor Data Quality Check

Scripts and results from checking all 62 time-point GeoJSON and parquet (original and light) files in [vuski/admdongkor](https://github.com/vuski/admdongkor) (South Korean administrative-dong boundary data). The reference commit checked is in `source_commit.txt` (master 078ef4a, 2026-12-12), and the library versions used are in `environment.txt`.

## Findings
1. A detached area of about 0.46㎢ in Geomamgyeongseo-dong, Seo-gu, Incheon (2826051500) belongs to no administrative dong from ver20200101 through the latest ver20261001. Through ver20191001 it was part of the Geomamgyeongseo-dong MultiPolygon, and in ver20191231 it was split into a separate row, so the same code appears twice. Its shape is in `results/missing_piece.geojson`.
2. Duplicate codes: emd_19901231 Songhyeon 1-dong · Songhyeonbon-dong (2229063000), sgg_2000~2002 Goesan-gun · Jeungpyeong Branch Office (43760, possibly intentional).
3. Two apparent typos in the README change history: ver20240101 "석수동"→"석수3동", ver20240401 "2024년 12월 27일" (December 27, 2024).
4. Old GeoJSON files (2012~2020.01) each contain 1–2 self-intersecting geometries (Hapjeong-dong, Gimje Mangyeong-eup, Ongjin Daecheong-myeon). These are already fixed in the parquet files.

The latest edition (ver20261001) is clean. 0 invalid geometries, 0 duplicate codes or names, GeoJSON, parquet, and light agree, 5 overlaps larger than 1㎡ (maximum 707㎡, `results/overlaps.csv`), and no inland gaps.

## Reproducing
```bash
pip install "geopandas>=1.0" pyarrow
git clone https://github.com/vuski/admdongkor
python scripts/check_admdongkor.py ./admdongkor    # same results as results/check_output.txt
```
The `scripts/qa_*.py` files are the individual scripts used for the check. They take the input file path as the first argument and the folder to write results to as the second argument (the current folder if omitted).

## License
- Scripts and this document: MIT License (`LICENSE`)
- The geometries and tables in `results/` are extracted from the admdongkor data, so the original data's terms apply. See `DATA_NOTICE.md` below.
