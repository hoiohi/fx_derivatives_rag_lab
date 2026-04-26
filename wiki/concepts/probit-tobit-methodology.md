---
slug: probit-tobit-methodology
title: Probit vs Tobit in Hedging Studies
page_type: concept
sources:
  - geczy_minton_schrand_1997
  - adam_2002
  - kim_park_2015_korean_firms
last_updated: 2026-04-23
tags:
  - methodology
  - econometrics
---

## 선택 기준 요약
| 종속변수 형태 | 추천 모형 | 이유 |
|---|---|---|
| 헷지 사용 여부 (0/1) | Probit / Logit | binary latent index |
| 헷지 사용 강도 (≥ 0, 다수 0) | **Tobit** | censoring at zero |
| 강도 (모든 관측 > 0) | OLS (robust SE) | 정규가정 하 BLUE |

## Probit 프레임워크 (Géczy-Minton-Schrand 1997 이후 표준)
$y_i^* = X_i'\beta + \epsilon_i, \quad \epsilon_i \sim N(0,1)$,
관찰변수 $y_i = \mathbb{1}[y_i^* > 0]$ (FCD 사용 여부).
→ 사용 **결정**에 대한 marginal effect 해석 용이.

## Tobit (Adam 2002 계열)
$$y_i^* = X_i'\beta + \epsilon_i, \quad \epsilon_i \sim N(0, \sigma^2)$$
$$y_i = \max(0, y_i^*)$$

대부분의 기업이 $y = 0$(non-hedger)인 경우 OLS는 $\beta$를 bias.
**일관추정을 위해 Tobit 사용**.
- 한계효과: $\partial E[y_i|X_i] / \partial X_{ik}$는 conditional /
  unconditional 두 가지 (McDonald-Moffitt 1980 분해).

## 흔한 실수
1. $y=0$을 drop하고 OLS → **selection bias**.
2. $\log(1 + y)$ 변환 후 OLS → 분포가정 왜곡, coefficient 해석 불명.
3. Tobit 오차항 정규가정 위반 → semi-parametric Powell estimator 또는
   IV-Tobit 고려.
4. **Heckman two-step**은 사용여부와 강도의 결정요인이 다르다고 가정할 때
   (exclusion restriction 필요) 적합. 본 연구는 두 결정이 동일 이론에서
   나오므로 Tobit이 더 자연스러움.

## 국내 적용 고려사항
- DART 공시의 파생상품 주석에서 **명목금액**은 얻지만 delta-adjusted
  notional, duration은 대부분 누락 → intensity 측정 noise.
- 김·박 (@kim_park_2015_korean_firms) 이후 국내 연구는 `FCD 사용 더미`
  (probit) + `FCD 명목금액/총자산` (tobit) 병행이 관행.

## 본 연구의 spec
- **Main**: Tobit, 종속변수 `파생상품 명목금액 / 총자산`,
  주요 설명변수 **t-1 환율변동성 (연환산 std. of log-return)**,
  통제변수: size(log assets), leverage, foreign sales ratio,
  R&D/sales, industry FE, year FE.
- **Robustness**: probit (사용여부) 및 IV-Tobit (volatility의 잠재적
  endogeneity에 대해 industry-average volatility 등을 instrument로 시도).
→ [[methodology-design]] → [[hypothesis-development]]
