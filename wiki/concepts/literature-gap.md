---
slug: literature-gap
title: 선행연구와의 차별성 (Literature Gap)
page_type: research_note
sources:
  - bartram_brown_fehle_2009
  - kim_park_2015_korean_firms
  - allayannis_ofek_2001
last_updated: 2026-04-23
tags:
  - thesis
  - contribution
---

## 선행연구 포지셔닝

| 연구 | 대상 | 핵심 독립변수 | 방법 |
|---|---|---|---|
| Géczy et al. (1997) | US 1990 | 기업특성 | Probit |
| Allayannis-Ofek (2001) | S&P 500 (1993) | FCD 사용 → exposure | 2-step OLS |
| Bartram et al. (2009) | 47개국 (2000) | 국가수준 vol 포함 | Probit |
| → 상세 paper page: [[paper-bartram-brown-fehle-2009]] | | | |
| Adam (2002) | 금광업 | 투자기회 | Tobit |
| 김·박 (2015) | KOSPI (2005-2012) | 기업특성, 재벌 | Probit/Tobit |
| **본 연구** | **KOSPI+KOSDAQ (2019-2023)** | **t-1 환변동성** | **Tobit + robustness** |

## 기여 4가지

### 1. 시계열 동태 효과의 직접 식별
선행연구 대부분은 국가간·기업간 **cross-section** 변동만 활용.
국가수준 vol 효과(Bartram et al. 2009)도 국가 고정효과일 뿐.
본 연구는 **동일 국가·동일 기업 내** t-1 → t 변화를 식별.

### 2. 2019-2023 체제변화 구간
- COVID 충격 (2020-2021)
- 금리인상·KRW 약세 (2022-2023)
이 기간은 환변동성의 **exogenous 변이가 풍부** → identification에 유리.
동시에 국내 실증연구 중 이 구간을 다룬 대형 샘플 연구 부재.

### 3. KOSDAQ 포함
김·박 (@kim_park_2015_korean_firms) 등 국내 선행연구는 대부분 KOSPI.
KOSDAQ 중소기업의 환변동성 탄력성을 별도 검증 (→ H3).

### 4. 방법론 조합
- Tobit (main) + Probit (robustness) + GARCH vol + Heckman 보조.
- 표준오차 이중 clustering.
- 선행 국내연구보다 entropy-rich한 방법론.

## 남은 gap / 후속 연구 주제
- 본 연구도 아직 IV 전략이 약함 (industry-average vol 외 적절한 instrument 부재).
- Natural hedging의 엄밀한 통제는 여전히 과제.
- ESG / 공급망 변동성 같은 newer volatility source는 별개 연구 가치.

→ [[hypothesis-development]] · [[methodology-design]] · [[korean-derivatives-market]]
