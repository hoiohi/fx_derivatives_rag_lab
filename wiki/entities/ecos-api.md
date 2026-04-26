---
slug: ecos-api
title: ECOS (한국은행 경제통계시스템) API
page_type: data_source
sources: []
last_updated: 2026-04-23
tags:
  - data
  - korea
---

## 소스 개요
한국은행이 운영하는 경제통계 OpenAPI. 환율, 금리, GDP 등 시계열 제공.

## 본 연구에서의 역할
원/달러 환율 일별 시계열 수집 → t기 연환산 변동성 산출
→ 핵심 독립변수 $\sigma^{FX}_{t-1}$.

## API 사용
- 통계표 코드 예: `036Y004` (일별 원/달러 매매기준율).
- 응답 포맷: JSON / XML.
- 요청 URL 예:
  `http://ecos.bok.or.kr/api/StatisticSearch/{API_KEY}/json/kr/1/1000/036Y004/DD/20190101/20231231`

## Python pipeline 예시
```python
import requests, pandas as pd
url = (
    f"http://ecos.bok.or.kr/api/StatisticSearch/{API_KEY}/json/kr/"
    f"1/10000/036Y004/DD/20190101/20231231"
)
rows = requests.get(url).json()["StatisticSearch"]["row"]
df = pd.DataFrame(rows)
df["TIME"] = pd.to_datetime(df["TIME"])
df["rate"] = df["DATA_VALUE"].astype(float)
df = df.sort_values("TIME").set_index("TIME")
df["logret"] = np.log(df["rate"]).diff()
annual_vol = df["logret"].resample("Y").std() * np.sqrt(252)
```

## 변동성 측정 robustness
- 1. historical std (위 예).
- 2. 월 단위 rolling std → 연간 평균.
- 3. GARCH(1,1) conditional volatility.
- 4. realized variance (일별 log-return 제곱합).

본 연구는 (1)을 main으로, (2)(3)을 robustness로 사용.

→ [[methodology-design]]
