---
slug: financial-distress-cost
title: Financial Distress Cost
page_type: concept
sources:
  - smith_stulz_1985
  - geczy_minton_schrand_1997
last_updated: 2026-04-23
---

## 정의
재무곤경(financial distress)이란 기업이 채무이행에 어려움을 겪는 상태.
그 비용은 크게 두 가지.

### 직접비용 (direct cost)
파산·회생 과정의 법률비, 자문비, 행정비. Andrade-Kaplan (1998)은 상장
미국 기업 기준 ex-ante 기업가치의 약 10~20% 수준으로 추정.

### 간접비용 (indirect cost)
- 고객 이탈 (보증, A/S, 제품 수명 신뢰 하락)
- 공급업체의 신용한도 축소·현금결제 요구
- 핵심인력 이탈
- 경쟁자의 공격적 pricing
- 투자기회 포기
간접비용이 실제로 훨씬 크다는 것이 후속 문헌의 컨센서스.

## 곤경확률과 헷지
레버리지 $D/V$가 높을수록 cash flow shock에 대한 곤경확률이 exponentially
증가. 헷지로 cash flow 분산을 낮추면 tail event 확률이 유의미하게 감소.

$$P(\text{distress}) = P(CF < \text{debt service}) \downarrow$$

단순 모형에서 곤경확률은 $CF$ 분포의 왼쪽 꼬리 면적이고, 표준편차 감소는
꼬리면적을 더 크게 줄인다 (non-linear).

## Testable Prediction
**레버리지 ↑ → 헷지 사용 확률·강도 ↑** — Smith-Stulz의 대표 예측.

실증 결과는 mixed:
- Géczy, Minton, Schrand (@geczy_minton_schrand_1997): leverage 약한 유의성.
- Allayannis & Ofek (2001): leverage 무의.
- Bartram, Brown, Fehle (2009): 국제 표본에서 유의 (+).
- 국내 (@kim_park_2015_korean_firms): **무의** — 한국의 은행-기업 관계로
  distress cost 흡수력이 다를 가능성.

## 본 연구와의 연결
- 환변동성이 높을수록 외화 익스포져가 있는 기업의 cash flow 분산이
  증가 → 곤경확률 증가 → 헷지 유인 증가.
- 레버리지는 본 연구의 핵심 통제변수. 이론상 (+)여야 하지만 국내 선행연구
  결과를 고려해 **산업 FE와 함께 통제하되 계수 방향에 대한 prior는 약하게** 둠.
- → [[hedging-theory]] → [[hypothesis-development]]
