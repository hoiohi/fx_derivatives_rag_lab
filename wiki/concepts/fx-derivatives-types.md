---
slug: fx-derivatives-types
title: FX Derivatives Types
page_type: concept
sources:
  - allayannis_ofek_2001
  - bartram_brown_fehle_2009
last_updated: 2026-04-23
tags:
  - product
  - practical
---

## 분류 개요
본 논문에서 "derivatives usage" 측정 대상이 되는 통화파생 유형.

## 주요 유형

### FX Forward / Outright
- 미래 특정시점 환율을 현재 고정. 가장 단순한 헷지 수단.
- 한국에서는 수출기업의 가장 흔한 헷지 수단.
- DART 공시 주석에 "선물환" 또는 "파생상품자산/부채 - 통화선도" 형태로 기재.

### FX Swap
- 동일 금액의 현물매입과 선물매도(또는 반대)를 동시에.
- 단기 funding 용도가 많음. 실무적으로 FX forward와 구분 필요.
- 본 논문에서는 **hedging 목적이 명확한 forward/option만 FCD로 집계**하는
  기존 문헌 관행을 따를지 검토 필요.

### FX Option
- 권리(call/put)만 가짐. premium 지불.
- non-linear 헷지 → 양의 볼록성이 필요한 경우(예: 경매 입찰) 유용.
- 한국에서는 KIKO(knock-in knock-out) 사태(2008) 이후 regulator 주목.

### Cross-Currency Swap (CRS)
- 원금 + 금리 cash flow를 통화간 교환.
- 주로 외화부채 조달 + 원화 funding 필요한 기업·은행의 수단.
- **FX + IR 혼합 상품**이므로 FX derivatives vs IR derivatives 분류 주의.
- 김소연의 실무 영역 (외화운용실): CRS basis spread, KRW basis 등이 핵심.

## 측정 이슈 (본 연구)
1. **명목금액의 합산성 문제**: forward + option delta-adjusted notional은
   직접 합산 불가. 단순 notional sum은 효과적 헷지 강도를 왜곡.
2. **Duration / Delta 정보 부재**: DART 주석 공시만으로는 지속기간·델타
   추정 어려움.
3. **Speculation 여부 식별**: 헷지회계 적용 여부, 약정만기 만기일 패턴으로
   proxy.

## 본 연구의 measurement strategy
- Main measure: **FCD 명목금액 / 총자산** (Allayannis-Ofek 관행).
- Robustness 1: use dummy (probit).
- Robustness 2: IR derivatives 포함/제외 비교 — KRW 약세기 CRS가 IR과
  FX 어느 쪽으로 분류되었는지 sensitivity.

→ [[probit-tobit-methodology]] · [[fx-exposure]] · [[methodology-design]]
