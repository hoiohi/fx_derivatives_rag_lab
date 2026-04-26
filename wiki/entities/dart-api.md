---
slug: dart-api
title: DART (전자공시시스템) API
page_type: data_source
sources:
  - kim_park_2015_korean_firms
last_updated: 2026-04-23
tags:
  - data
  - korea
---

## 소스 개요
금융감독원 전자공시시스템. 상장·비상장 법인의 공시서류를 수집·제공.

## 본 연구에서의 역할
사업보고서·반기보고서 **주석**에서 파생상품 notional과 평가손익 수집.
`III. 재무에 관한 사항 → 주석 → 파생상품`에서 추출.

## API 핵심 엔드포인트
- `corpCode.xml` : 기업 고유번호 리스트
- `list.json` : 공시 리스트 조회 (pblntf_ty='A' 정기공시)
- `document.xml` : 공시 원문 zip (XBRL + HTML)

## 파싱 전략
- **XBRL 재무제표 태그**: 정형재무변수 확보.
- **HTML 주석**: 파생상품 notional 추출 — regex/BS4 + 표 구조 파싱.
- 한글·영문 혼용 column heading 표준화 작업 필요.

## 주의사항
- K-IFRS 도입(2011) 전후 주석 형식 상이 → 본 연구 기간(2019-2023)은 이슈 없음.
- 분·반기보고서의 파생 공시는 연간보다 덜 상세 → **annual 기준** 수집.
- 공시 지연·정정 고려해 ingest 시 `mdcfcd_cd` (정정코드) 확인.

## 본 연구 pipeline 예시 (PyCharm)
```python
from dart_api_client import DartClient
dart = DartClient(api_key=os.environ["DART_API_KEY"])
for year in range(2019, 2024):
    for corp in dart.list_corps(market="KOSPI"):
        report = dart.annual_report(corp.code, year)
        fcd = extract_fcd_notional(report)  # 사용자 정의
        db.insert(corp.code, year, fcd)
```

→ [[korean-derivatives-market]] · [[methodology-design]]
