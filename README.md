[한국어](README.md) | [English](README.en.md) | [简体中文](README.zh.md)

# admdongkor 데이터 품질 점검

[vuski/admdongkor](https://github.com/vuski/admdongkor)(대한민국 행정동 경계 데이터)의 62개 시점 GeoJSON과 parquet(원본·light)을 전부 점검한 스크립트와 결과입니다. 점검 기준 커밋은 `source_commit.txt`(master 078ef4a, 2026-12-12)이고, 사용한 라이브러리 버전은 `environment.txt`에 있습니다.

## 찾은 것
1. 인천 서구 검암경서동(2826051500)의 떨어진 약 0.46㎢ 구역이 ver20200101부터 최신 ver20261001까지 어느 행정동에도 들어 있지 않습니다. ver20191001까지는 검암경서동 MultiPolygon의 일부였고, ver20191231에서는 별도 행으로 나뉘어 같은 코드가 두 번 나옵니다. 모양은 `results/missing_piece.geojson`에 있습니다.
2. 코드 중복: emd_19901231 송현1동·송현본동(2229063000), sgg_2000~2002 괴산군·증평출장소(43760, 의도일 수 있음).
3. README 변경 이력의 오기로 보이는 곳 2곳: ver20240101 "석수동"→"석수3동", ver20240401 "2024년 12월 27일".
4. 옛 GeoJSON(2012~2020.01)에 자기교차 도형이 1~2개씩 있습니다(합정동, 김제 만경읍, 옹진 대청면). parquet에서는 이미 고쳐져 있습니다.

최신판(ver20261001)은 깨끗합니다. 잘못된 도형 0, 코드·이름 중복 0, GeoJSON·parquet·light 일치, 1㎡ 넘는 겹침 5곳(최대 707㎡, `results/overlaps.csv`), 내륙 틈 없음.

## 재현
```bash
pip install "geopandas>=1.0" pyarrow
git clone https://github.com/vuski/admdongkor
python scripts/check_admdongkor.py ./admdongkor    # results/check_output.txt 와 같은 결과
```
`scripts/qa_*.py`는 점검에 쓴 개별 스크립트입니다. 입력 파일 경로를 첫 번째 인자로, 결과를 쓸 폴더를 두 번째 인자(생략하면 현재 폴더)로 받습니다.

## 라이선스
- 스크립트와 이 문서: MIT License (`LICENSE`)
- `results/`의 도형·표는 admdongkor 데이터에서 뽑은 것이라 원 데이터의 조건을 따릅니다. 아래 `DATA_NOTICE.md`를 보세요.
