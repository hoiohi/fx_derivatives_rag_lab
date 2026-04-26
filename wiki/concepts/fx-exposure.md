---
slug: fx-exposure
title: Foreign Exchange Exposure
page_type: concept
sources:
  - allayannis_ofek_2001
  - bartram_brown_fehle_2009
last_updated: 2026-04-23
---

## 개념 구분
FX exposure는 3가지로 분리된다 (표준 IFRS/회계 분류).

| 구분 | 정의 | 회계 처리 |
|---|---|---|
| **Transaction** | 외화표시 미결제 거래 (매출채권, 매입채무) | P&L 즉시 반영 |
| **Translation** | 해외자회사 재무제표의 모회사 통화 환산 | 기타포괄손익 (OCI) |
| **Economic** | 환율 변화가 기업가치(미래현금흐름)에 주는 장기 영향 | 회계상 인식 X |

## 측정 방법

### 1) 회계기반 (accounting exposure)
재무제표 주석에서 외화표시 자산·부채, 외화매출 비중 등을 직접 추출.
→ transaction/translation exposure 포착에 적합.

### 2) 시장기반 (market-based; Adler-Dumas 1984)
기업 주식수익률을 환율변동률에 회귀:
$$R_{i,t} = \alpha_i + \beta_i^m R_{m,t} + \beta_i^{FX} \Delta e_t + \epsilon_{i,t}$$
$\beta_i^{FX}$가 기업별 environmental exposure.
Allayannis-Ofek (@allayannis_ofek_2001)이 활용한 접근.

### 3) 현금흐름기반 (cash flow exposure; Flood-Lessard 1986)
장기 EBITDA / operating cash flow를 환율에 회귀. 실증적으로 구현 어려움.

## 자연헷지 (operational hedging)
FCD 외에 **외화부채-외화매출 매칭**, 해외생산 현지화, 외화결제 통화 다변화 등도
exposure를 줄인다. 이를 통제하지 않으면 FCD의 순효과가 과대추정됨.

Allayannis-Ofek의 기여는 **외화부채를 별도 통제변수로 포함**하여 financial
hedging의 고유 효과를 분리한 점.

## 한국 기업 특성
- 수출 비중 높은 대기업(삼성전자, 현대차 등)은 natural hedge와 financial
  hedge 병행.
- 중소기업은 natural hedge 여력 적어 FCD 의존도 높음 → 환변동성에 더 민감.
- → H3 (규모효과)는 양방향 해석 가능 — 본 연구에서는 **대기업 쪽에서
  FCD 탄력성이 더 크다**는 관계 예상.

## 본 연구와의 연결
- 본 연구의 종속변수는 FCD notional/총자산으로 **financial hedging만**
  측정 → natural hedging 통제를 위해 **외화매출 비중, 외화부채 비중**을
  통제변수로 포함.
- exposure 측정은 통제변수 생성에만 사용 (핵심 독립변수는 환변동성 자체).

→ [[fx-derivatives-types]] · [[methodology-design]]
