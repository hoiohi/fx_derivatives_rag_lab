---
slug: korean-derivatives-market
title: Korean Firms' Derivatives Market
page_type: concept
sources:
  - kim_park_2015_korean_firms
last_updated: 2026-04-23
tags:
  - korea
  - empirical-context
---

## 시장 개요
한국 비금융기업의 파생상품 사용은 1990년대 후반 외환위기 이후 급속 확산.
상장기업 사용률은 선진국 표본과 비교할만한 수준으로 상승 (@bartram_brown_fehle_2009).

## 주요 이벤트 및 제도 변화
- **1997 아시아 외환위기**: 헷지 부재의 비용을 경험, 이후 사용률 급증.
- **2008 KIKO(Knock-In Knock-Out) 사태**: 중소 수출기업이 판매한 복합파생
  에서 대규모 손실. 사법·규제 파장 크고 옵션 사용 감소.
- **2011 K-IFRS 전면 도입**: 헷지회계 기준 도입으로 공시 질 개선.
- **COVID-19 (2020~)**: KRW 변동성 급등, 파생 사용 패턴 구조변화.
- **2022~2023 금리인상 사이클 + KRW 약세**: CRS/IRS 사용 급증.

## 국내 실증 특징 (@kim_park_2015_korean_firms)
1. 외화매출 비중, 수출집중도가 가장 강한 결정요인.
2. **재벌 계열사** dummy가 유의 (+) — 그룹 차원 리스크관리 표준화.
3. 레버리지는 **무의** — 미국·유럽 결과와 상이. 은행-기업 장기관계로
   distress cost의 직접적 영향이 약한 가능성.
4. 2008 GFC 전후 구조변화 존재.

## 데이터 소스

### DART (전자공시시스템)
사업보고서 → 주석 → 파생상품 항목에서 명목금액, 평가손익 수집.
API 기반 자동화 가능. → [[dart-api]]

### FnGuide / TS2000 / Kis-Value
기업재무제표 통제변수.

### ECOS (한국은행 경제통계시스템)
원/달러 환율 시계열, 원/엔, 원/유로 등. 환변동성 산출.
→ [[ecos-api]]

## 본 연구 (2019-2023)의 특이점
- 표본 기간이 **고변동성·구조변화 기간** (COVID + 금리인상 + KRW 약세).
  → 환변동성의 exogenous 변이가 풍부 → identification에 유리.
- 국내 선행연구(김·박 2015 등) 이후 10년 경과 → 구조변화 재검증 의의.
- KOSDAQ 포함 → 중소기업의 환변동성 탄력성 별도 검증 가능 (H3).

→ [[hypothesis-development]] · [[methodology-design]]
