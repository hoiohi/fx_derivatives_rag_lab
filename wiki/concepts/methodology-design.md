---
slug: methodology-design
title: 본 연구의 추정 모형 (Methodology Design)
page_type: research_note
sources:
  - geczy_minton_schrand_1997
  - adam_2002
  - bartram_brown_fehle_2009
  - kim_park_2015_korean_firms
last_updated: 2026-04-23
tags:
  - thesis
  - methodology
---

## 표본
- KOSPI + KOSDAQ 상장 비금융기업, 2019~2023 annual.
- 금융·보험업, 지주회사 제외.
- 최소 자산 50억원 / 최소 매출 30억원 필터.

## 변수 정의

### 종속변수 (Derivatives Usage)
$$\text{FCD}_{i,t} = \frac{\text{Notional amount of FX derivatives}_{i,t}}
                         {\text{Total assets}_{i,t}}$$
- 다수 기업이 $= 0$ → censoring at zero → **Tobit** 적합.
  → [[probit-tobit-methodology]]
- Robustness: `FCD dummy` (probit) 병행.

### 핵심 독립변수 (FX Volatility, t-1)
$$\sigma^{FX}_{t-1} = \sqrt{252} \cdot \text{std}\big(\Delta \ln S_d\big)_{d \in t-1}$$
- $S_d$ = KRW/USD 일별 종가 (ECOS API).
- Robustness: GARCH(1,1) conditional vol, 6-month rolling window.
- **t-1 사용 이유**: (i) endogeneity — 사용이 vol에 영향 불가, (ii) 헷지
  의사결정의 정보 lag.

### 통제변수
- **Size** = $\ln(\text{Total assets})$
- **Leverage** = Total debt / Total assets
- **Foreign sales ratio** = 외화매출 / 총매출 (자연헷지 통제)
- **Foreign debt ratio** = 외화부채 / 총부채
- **R&D intensity** = R&D / Sales (투자기회 proxy — FSS 가설)
- **Industry FE** (KSIC 2-digit)
- **Year FE** (2019, 2020, 2021, 2022, 2023)
- **Chaebol dummy** (공정위 지정 기업집단)

## Baseline 추정식 (Tobit)
$$
\text{FCD}^*_{i,t} = \beta_0 + \beta_1 \sigma^{FX}_{t-1}
  + \gamma' \mathbf{X}_{i,t-1}
  + \delta_j + \tau_t + \epsilon_{i,t}
$$
$\text{FCD}_{i,t} = \max(0, \text{FCD}^*_{i,t})$. 핵심 계수는 $\beta_1$.

## H2 Moderating Spec (Interaction)
$$
\text{FCD}_{i,t} = \cdots + \beta_1 \sigma^{FX}_{t-1}
  + \beta_2 \text{ForSales}_{i,t-1}
  + \beta_3 (\sigma^{FX}_{t-1} \times \text{ForSales}_{i,t-1}) + \cdots
$$
$\hat{\beta}_3 > 0$이면 H2 지지.

## H3 Size/Chaebol Split
- subsample: 자산 상위 25% vs 하위 75%에서 $\beta_1$ 비교.
- 또는 $\sigma^{FX}_{t-1} \times \text{Chaebol}$ interaction.

## 추정·표준오차
- Statsmodels `TobitModel` 또는 Stata `tobit`.
- 표준오차: **이중 clustering (firm, year)** — Petersen (2009).
- 유의수준: 5% 주, 1%/10% 참조.

## Diagnostics
- 잔차 normality check (Tobit 가정).
- 다중공선성 (VIF) — volatility가 연도 FE와 correlate 가능.
- endogeneity 의심 시 IV-Tobit 보조 — industry-average vol을 instrument.

## 확장 / Robustness 로드맵
1. volatility 대체측정 (GARCH, realized variance)
2. GFC / COVID subsample 분리
3. Double-hurdle model (사용결정 + 강도결정 분리)
4. 기업 fixed effect 추가 (within-firm 변이만)

→ [[hypothesis-development]] · [[literature-gap]]
