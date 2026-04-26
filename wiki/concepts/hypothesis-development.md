---
slug: hypothesis-development
title: 본 연구의 가설 개발
page_type: research_note
sources:
  - smith_stulz_1985
  - froot_scharfstein_stein_1993
  - bartram_brown_fehle_2009
  - kim_park_2015_korean_firms
last_updated: 2026-04-23
tags:
  - thesis
  - hypothesis
---

## 가설 체계
본 논문 "Effect of Exchange Rate Volatility on Derivatives Usage"는
선행 이론·실증을 종합하여 다음 3개 가설을 도출한다.

### H1 (Main Hypothesis)
**t-1기 환율변동성이 높을수록 t기 파생상품 사용이 증가한다.**

- 이론적 근거:
  - [[hedging-theory]]의 distress cost 및 tax convexity 채널이
    환변동성 증가 시 더 크게 작동.
  - [[underinvestment-hypothesis]] — 환변동성은 외화매출 기업의
    내부현금 분산을 증가시켜 underinvestment 위험 확대.
- 실증적 근거:
  - Bartram, Brown, Fehle (@bartram_brown_fehle_2009) 국가수준
    변동성의 (+) 효과 보고. 본 연구는 이를 시계열 동태 효과로 확장.

### H2 (Moderating Effect — 외화매출 비중)
**외화매출 비중이 높은 기업일수록 환변동성의 파생사용 증가 효과가 크다.**

- 이론적 근거: 환노출이 본질적으로 큰 기업일수록 동일한 변동성 증가가
  더 큰 cash flow 분산을 유발.
- 실증 spec: $\text{Vol}_{t-1} \times \text{ForSales}_{i,t-1}$ interaction.

### H3 (Institutional / Size Effect)
**대기업 및 재벌 계열사에서 환변동성-파생사용 관계가 더 강하게 나타난다.**

- 이론적 근거:
  - 거래비용 가설 (@geczy_minton_schrand_1997): 소기업은 FCD 접근비용이
    커서 변동성에 대한 탄력성이 낮음.
  - 국내 재벌효과 (@kim_park_2015_korean_firms): 그룹 차원의 표준화된
    리스크관리 체계가 변동성에 민감하게 반응.
- 실증 spec: subsample split (large vs small), chaebol dummy interaction.

## 예상 결과와 해석 전략
| 결과 패턴 | 해석 |
|---|---|
| H1 유의(+), H2 유의(+), H3 유의(+) | 이론 full support |
| H1 유의(+), H2 무의 | 변동성이 전체 평균적 효과만 |
| H1 무의, 산업 FE 유의 | **volatility와 FE 사이 collinearity** 의심 |
| H1 유의하되 R²가 낮음 | 경제적 유의성(magnitude) 평가 필요 |

## 예상 robustness check
- 변동성 측정 2가지: (i) 일별 log return의 연환산 std, (ii) GARCH(1,1) conditional vol.
- 모형 2가지: Tobit (main), Probit (robustness).
- 기간 subsample: COVID 기간(2020-2021) 제외/포함.
- 외생성 처리: t-1 lag + industry-average vol instrument.

→ [[methodology-design]]에 구체적 추정 스펙.
