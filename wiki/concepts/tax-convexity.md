---
slug: tax-convexity
title: Tax Convexity and Hedging
page_type: concept
sources:
  - smith_stulz_1985
last_updated: 2026-04-23
---

## 핵심 아이디어
유효세율 스케줄 $T(\pi)$가 세전이익 $\pi$에 대해 **볼록(convex)** 이면
Jensen 부등식에 의해:

$$E[T(\pi)] > T(E[\pi])$$

즉 이익변동성이 클수록 기대세 부담이 평균이익만 같다면 더 커진다.
→ 변동성 감소(헷지)가 after-tax cash flow 기대값 증가 = **기업가치 증가**.

## 볼록성의 원천
1. **NOL carry-forward 한도**: 손실이 무한정 이월되지 못함 → 손실구간의
   세율이 사실상 0, 이익구간은 양의 세율 → kinked convex.
2. **AMT (alternative minimum tax)**: 기본공제 초과 시 세율이 discontinuous
   하게 증가.
3. **투자세액공제의 최대한도**: 일정 이익 이상에서만 완전 활용.
4. **국가별 누진 법인세** (한국도 2단계 누진 구조 존재).

## 한국 세제 맥락 (본 연구 관련)
- 법인세율: 2023년 기준 9%~24% 4단계 누진.
- 이월결손금 공제한도: 각 사업연도 소득의 80% (대기업 기준).
- 이 구조 자체가 **mild convexity** — 손실구간에서는 당기세 0이지만
  이월공제 delay로 present value 감소.
- 실증적으로 Graham (1996) 등은 이런 한국-유사 구조에서도 convexity
  effect가 작지만 유의하게 검출됨을 보고.

## 실증 예측
- 손실 가능성이 높은(변동성 큰) 기업일수록 tax-convexity 헷지 유인 ↑.
- 이월결손금 보유 기업은 한계세율이 낮아 헷지 유인 오히려 ↓ (Graham-Smith 1999).

## 본 연구와의 연결
- 환변동성 ↑ → 이익 변동성 ↑ → tax convexity를 통한 헷지 유인 ↑.
- 이는 [[hedging-theory]]의 3채널 중 하나로, [[hypothesis-development]]의
  H1을 뒷받침하는 이론 기반.
- 다만 본 연구의 독립변수가 환변동성 그 자체이므로, tax 채널은 환노출이
  있는 기업(외화매출 비중 높음)에서만 작동 → H2(moderator)의 이론적 근거.
