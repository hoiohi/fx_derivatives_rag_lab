---
slug: hedging-theory
title: Value-Maximization Hedging Theory
page_type: concept
sources:
  - smith_stulz_1985
  - froot_scharfstein_stein_1993
  - geczy_minton_schrand_1997
last_updated: 2026-04-23
tags:
  - theory
  - foundation
---

## 핵심 논지
완전자본시장에서는 Modigliani-Miller에 의해 헷지가 기업가치와 무관하다.
실제 시장은 세제·곤경비용·정보비대칭·대리인문제 등 불완전성을 가지므로,
헷지가 **기업가치를 증가시킬 수 있는 채널**이 생긴다. 이것이
value-maximization hedging theory의 출발점이다 (@smith_stulz_1985).
→ 원전 요약: [[paper-smith-stulz-1985]]

## 3가지 메커니즘

### 1) 조세 (tax convexity)
유효세율 스케줄이 볼록(convex)이면 세전이익 변동성 감소 → 기대세 절감.
형식적으로 $E[T(\pi)] > T(E[\pi])$ (Jensen 부등식). 볼록성의 원인: NOL
carry-forward 제한, AMT, 투자세액공제의 비선형성. → [[tax-convexity]]

### 2) 재무곤경비용 (financial distress cost)
파산·재조직 시 직접비용(법률·자문)과 간접비용(고객이탈·공급업체 신용축소·
핵심인력 이탈)이 발생. 현금흐름 변동성 ↓ → 곤경확률 ↓ → 기대 곤경비용 ↓.
레버리지 높은 기업일수록 헷지 유인이 크다는 testable prediction.
→ [[financial-distress-cost]]

### 3) 경영자 유인 (managerial risk aversion)
경영자의 부와 인적자본이 기업에 집중될 때, 분산투자 가능한 주주와 달리
체계적·비체계적 위험 모두를 기피. 따라서 대리인 문제로 인한 과도한 헷지
(또는 보상구조에 따라 과소한 헷지)가 발생 가능.

## 확장 — underinvestment 채널
Froot, Scharfstein, Stein (1993)은 별도의 4번째 채널을 제시한다:
외부자금조달 비용이 볼록이면 현금흐름 변동성이 투자기회 포기(underinvestment)
를 유발. 헷지로 현금흐름과 투자기회를 동기화 → 기대투자 증가 → 가치증가.
→ [[underinvestment-hypothesis]] (@froot_scharfstein_stein_1993)

## Testable Implications
- 레버리지 ↑ → 헷지 확률·강도 ↑
- 외화매출 비중 ↑ → FCD 사용 ↑
- R&D 집약도 ↑ (투자기회 풍부) → 헷지 ↑
- 기업규모 ↑ → 헷지 ↑ (규모의 경제 / 고정비용 가설)
이 예측들은 Géczy, Minton, Schrand (@geczy_minton_schrand_1997) 이후
FCD 실증연구의 표준 spec으로 자리잡았다.
→ [[probit-tobit-methodology]]

## 본 연구와의 연결
본 논문은 이 이론틀에서 **환율변동성 자체를 exogenous shock**로 삼아,
variance의 증가가 헷지사용(파생사용)을 증가시키는지를 직접 검증한다.
Smith-Stulz가 제시한 distress cost, tax convexity 채널 모두 환변동성이
높을수록 더 크게 작동 → 헷지 유인 강화 → **H1: 환변동성↑(t-1) → 파생사용↑(t)**.
