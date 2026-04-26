# FX Derivatives wiki-LLM RAG Lab
## 2026 Spring Mid-term — AI Finance (GSE-SG)

- **과목**: AI Finance (GSE)
- **학생**: 홍이호이 (학번 XXXXXXXX)
- **마감**: 2026-04-25 23:59:59
- **제출물**: 본 zip (wiki-LLM RAG lab 전체) + 서술형 답안

---

## 🎯 본 제출물의 설계 의도

교수님이 제시하신 [`rag_lab/`](https://github.com/cschung7/2026-spring-gse-AIFinance/tree/main/rag-lab/rag_lab)
의 3-layer 아키텍처 (Raw → Wiki → Schema)를 **본인 석사 논문 주제의 선행연구
관리용**으로 재구현했다.

> 주제: *Effect of Exchange Rate Volatility on Derivatives Usage*

Karpathy의 `llm-wiki.md` 패턴을 그대로 따라가되,
- raw/ 에는 본 논문과 직접 관련된 7편의 핵심 선행연구를,
- schema/ 에는 본 논문의 가설 체계(H1~H3)가 그대로 반영된 PageSpec을,
- wiki/ 에는 이론·방법론·가설·국내맥락이 [[wikilink]]로 연결된 지식
  네트워크를 배치했다.

덕분에 본 제출물은 **중간고사 답안이자 동시에 석사 논문 literature
review의 working draft**로 기능한다. 단순 replication을 넘어 "wiki-LLM이
실제 연구 workflow에 주는 가치"를 체험하는 것이 설계 목표다.

---

## 📁 디렉토리 구조

```
fx_derivatives_rag_lab/
├── ANSWERS_DRAFT.md       ⭐ Q1-Q3 서술형 답안 + Q4/Graphify 설명
├── CLAUDE.md              — harness layer (에이전트 제약 규약)
├── README.md              — 본 파일
├── requirements.txt
│
├── raw/                   — 불변 source (사람이 관리)
│   ├── sources.json
│   ├── smith_stulz_1985.md              (이론 foundation)
│   ├── froot_scharfstein_stein_1993.md  (underinvestment)
│   ├── geczy_minton_schrand_1997.md     (probit baseline)
│   ├── allayannis_ofek_2001.md          (exposure-hedge)
│   ├── adam_2002.md                     (Tobit 방법론)
│   ├── bartram_brown_fehle_2009.md      (국제 실증)
│   └── kim_park_2015_korean_firms.md    (국내 선행)
│
├── wiki/                  — LLM이 생성·유지 (이미 seed 10개+ 완료)
│   ├── index.md
│   ├── concepts/          (개념 10개: hedging-theory, tobit, hypothesis 등)
│   ├── papers/            (논문 entry 2개)
│   └── entities/          (dart-api, ecos-api)
│
├── schema/
│   └── pages.json         — 추적할 PageSpec 명세
│
└── src/                   — 실행 가능한 3 operations + baseline
    ├── ingest.py          (routing + synthesis)
    ├── query.py           (shallow + deep + file-back)
    ├── lint.py            (orphan / stale / broken-link 결정론적)
    ├── rag_baseline.py    (TF-IDF 전통 RAG, 비교 실험용)
    └── utils.py
```

---

## 🚀 실행 방법

### 1. 의존성 설치
```bash
pip install -r requirements.txt
```

### 2. (선택) Anthropic API 키 설정
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```
API 키가 없어도 `utils.py`의 **mock mode**로 구조 시연은 가능하다.
실제 ingest/query는 키 설정 후에만 유의미한 결과를 낸다.

### 3. 3 Operations 실행

```bash
# Ingest — 전체 raw source를 wiki로 compile
python -m src.ingest

# Query — 자연어 질문 (옵션: --save로 답변을 wiki에 file-back)
python -m src.query "왜 본 연구에서 Tobit을 사용하는가?" --save
python -m src.query "환변동성이 distress cost 채널로 어떻게 작용하는가?"

# Lint — wiki 건강검진
python -m src.lint
```

### 4. 전통 RAG과 비교
```bash
# 동일 질문에 전통 RAG으로 답해보기
python -m src.rag_baseline "왜 본 연구에서 Tobit을 사용하는가?"

# wiki-LLM 결과와 나란히 비교하면 Q3에서 주장한 개선점이
# 구체적으로 드러난다.
```

---

## ✅ 현재 lint 상태

```
total issues: 3
  missing_page    3   # smith-cw, stulz-rm, froot-ka (author entity 미작성)
```

저자 entity page 3개는 **추후 ingest로 채워질 TODO**를 lint가 자동으로
포착한 것이며, 이것이 harness engineering의 가치 — 사람이 일일이 체크
하지 않아도 시스템의 불변식(invariant)을 기계적으로 보장한다는 점을
보여준다. orphan · stale · broken link 는 모두 0.

---

## 🔗 본 논문(석사논문)과의 연결

본 lab의 각 wiki page는 본 논문의 가설/방법론과 직접 연결되도록 설계되
었다. 예:

- [[hedging-theory]] → 본 논문 이론 backbone (H1 근거)
- [[underinvestment-hypothesis]] → H1 경제적 메커니즘
- [[probit-tobit-methodology]] → 본 논문 추정 spec 정당화
- [[hypothesis-development]] → H1/H2/H3 체계 정리
- [[methodology-design]] → Tobit 회귀식 + 변수 정의
- [[literature-gap]] → 본 논문의 기여 4가지
- [[korean-derivatives-market]] → 국내 제도적 맥락
- [[dart-api]], [[ecos-api]] → 본 논문 data pipeline

결과적으로 본 제출물은 중간고사 답안이자, 동시에 석사 논문 Literature
Review 섹션의 구조화된 작업본이다.

---

## 📖 참고 자료

- Karpathy, A. (2026). `llm-wiki.md` — LLM Knowledge Base pattern.
- Hashimoto, M. (2026). "Harness Engineering" — Vibe coding의 진화형.
- Shamsi, S. (2026). [Graphify](https://github.com/safishamsi/graphify)
  — wiki-LLM의 graph layer 확장.
- 교수님 제공 수업 repo: `cschung7/2026-spring-gse-AIFinance`.
