[한국어](README.md) | [English](README.en.md) | [简体中文](README.zh.md)

# admdongkor 数据质量检查

对 [vuski/admdongkor](https://github.com/vuski/admdongkor)（韩国行政洞边界数据）的 62 个时间点的 GeoJSON 和 parquet（原版与 light 版）全部进行检查的脚本与结果。检查所依据的提交见 `source_commit.txt`（master 078ef4a，2026-12-12），所用库版本见 `environment.txt`。

## 检查发现
1. 仁川西区黔岩景西洞（2826051500）一处分离的约 0.46㎢ 区域，从 ver20200101 到最新版 ver20261001 不属于任何行政洞。到 ver20191001 为止它还是黔岩景西洞 MultiPolygon 的一部分，在 ver20191231 中被拆为单独一行，因此同一代码出现了两次。其形状见 `results/missing_piece.geojson`。
2. 代码重复：emd_19901231 松岘1洞·松岘本洞（2229063000），sgg_2000~2002 槐山郡·曾坪派出所（43760，可能是有意为之）。
3. README 变更记录中两处疑似笔误：ver20240101 "석수동"→"석수3동"，ver20240401 "2024년 12월 27일"（2024年12月27日）。
4. 旧版 GeoJSON（2012~2020.01）各有 1~2 个自相交几何图形（合井洞、金堤万顷邑、瓮津大青面）。parquet 中已经修复。

最新版（ver20261001）很干净。无效几何图形 0 个，代码·名称重复 0 个，GeoJSON、parquet 与 light 一致，大于 1㎡ 的重叠有 5 处（最大 707㎡，`results/overlaps.csv`），内陆无空隙。

## 复现
```bash
pip install "geopandas>=1.0" pyarrow
git clone https://github.com/vuski/admdongkor
python scripts/check_admdongkor.py ./admdongkor    # 与 results/check_output.txt 相同的结果
```
`scripts/qa_*.py` 是检查时使用的各个脚本。它们以输入文件路径为第一个参数，以写入结果的文件夹为第二个参数（省略时为当前文件夹）。

## 许可证
- 脚本与本文档：MIT License（`LICENSE`）
- `results/` 中的几何图形与表格是从 admdongkor 数据中提取的，因此适用原数据的条款。请参阅下面的 `DATA_NOTICE.md`。
