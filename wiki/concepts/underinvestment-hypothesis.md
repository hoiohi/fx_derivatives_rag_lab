---
slug: underinvestment-hypothesis
title: Underinvestment Hypothesis (FSS 1993)
page_type: concept
sources:
  - froot_scharfstein_stein_1993
  - geczy_minton_schrand_1997
  - adam_2002
last_updated: 2026-04-23
tags:
  - theory
  - extension
---

## 핵심 논지
Froot, Scharfstein, Stein (@froot_scharfstein_stein_1993)은
Smith-Stulz의 세가지 채널 외에 **투자-현금흐름 coordination** 채널을 제시.

완전자본시장이 아닌 경우 외부자금조달비용 $C(e)$가 발행액에 대해 convex.
기업가치 함수 $V = f(I)$도 concave ($f' > 0, f'' < 0$).

$$\max_{e} \; E\big[f(w + e) - C(e)\big]$$

여기서 $w$는 내부현금. $w$의 분산이 크면 나쁜 $w$ 상태에서 외부조달
비용이 비례 이상으로 커져 최적 $I^*$ 대비 투자부족(underinvestment)
발생. 헷지로 $\mathrm{Var}(w)$를 낮추면 기대투자·기대가치 증가.

## Testable Predictions
- **투자기회 풍부한 기업일수록 헷지 유인 강함** — R&D 집약도, growth option.
- **내부현금흐름과 투자기회의 상관이 낮거나 반대일수록** 헷지 필요성 ↑.
  - 대표 예: 항공사 (유가 ↑ → 비용 ↑, 동시에 투자기회는 유지).
- **자본시장 마찰이 큰 국가·시기**일수록 헷지 확률 ↑.

## 실증적 지지
Adam (@adam_2002)은 금광업종에서 Tobit으로 사용강도(intensity)를
설명할 때 투자기회 변수(매장량 확장 투자)가 유의한 (+) 계수를 가짐을
확인하여 FSS 가설에 직접 증거를 제공.
→ [[probit-tobit-methodology]]

## 비판 및 대안 가설
- Tufano (1996): 금광업종에서 FSS보다 **경영자 헷지** 가설이 지배적.
- DeMarzo-Duffie (1995): 정보비대칭 환경에서 signaling 모형은
  *헷지 안 하는 것이 최적*인 경우가 있음.

## 본 연구와의 연결
- 환율변동성 증가는 외화매출 기업에게 내부현금 변동성 증가 → 투자기회
  포기 위험 증가 → 헷지 유인 증가로 직접 연결된다.
- 본 논문은 이 메커니즘이 실제로 작동하는지를, 산업·기업 규모를 통제한
  뒤 **t-1 lagged volatility** 계수의 유의성으로 검증.
- 이론상 H1의 경제적 기반이 바로 이 underinvestment 채널 + distress 채널
  의 결합이다. → [[hedging-theory]] → [[hypothesis-development]]
