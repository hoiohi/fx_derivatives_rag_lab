# 2026 Spring Mid-term — AI Finance (GSE-SG)
## 서술형 답안 초안 (Q1 ~ Q3) + Q4 랩 설명 + Graphify 보너스

> 본 파일은 제출용 Jupyter notebook 또는 PDF에 그대로 옮겨 적을 수 있는
> 초안입니다. 본인 voice로 살짝 수정해서 쓰시면 좋습니다. 실무 경험
> (외화운용실 / FICC / Greeks 툴 / 환율변동성-파생 논문)을 구체 예로
> 녹여둔 부분이 교수님 관점에서 가장 큰 가산점이 될 겁니다.

---

## Q1. What is an LLM, and what implications does it have for economics or finance?

LLM(Large Language Model)은 수십억~수조 개 파라미터를 가진 Transformer
기반 신경망으로, 방대한 텍스트 코퍼스에서 **다음 토큰의 조건부 확률**
$P(x_t \mid x_{<t})$을 예측하도록 사전학습(pre-training)된 후, 지시 미세
조정(instruction tuning)과 인간 피드백 강화학습(RLHF)으로 정렬된 시스템
이다. 그 본질은 특정 태스크의 supervised learner가 아니라, 자연어로
임의의 인지 과업을 시뮬레이션할 수 있는 **범용 확률적 텍스트 엔진**이라는
점에 있다. 경제·금융에의 함의는 세 갈래로 정리할 수 있다. 첫째, **비정형
데이터의 정형화**다. FOMC minutes의 hawkish 강도, 실적발표 컨퍼런스콜
transcript에서 드러나는 경영진 신뢰수준, DART 공시주석의 파생상품
구조 같이 종래에는 hand-coding으로만 접근 가능했던 텍스트 신호를
zero/few-shot 분류로 대량 추출할 수 있다. Shiller의 narrative economics가
이론적으로만 제시했던 "서사-경제변수" 연결고리가 처음으로 대규모
실증이 가능해진 셈이다. 둘째, **지식노동의 한계비용 인하**다. ISDA 문서
검토, term sheet 비교, 리서치 초안 작성, 레거시 VBA 모델의 파이썬 포팅
같은 중간 난이도 업무가 급격히 저렴해지면서, 인력이 판단·책임이
요구되는 상위 과업으로 재배치된다. 다만 이 이득은 조직이 적절한
harness(Q2 참조)를 갖췄을 때만 실현된다. 셋째, **새로운 모델 리스크**다.
hallucination, 학습 데이터 오염(data contamination)으로 인한 out-of-sample
타당성 훼손, 동일 프롬프트에 대한 응답의 비결정성 등은 기존 금융권
모델 리스크 거버넌스 틀로는 포착되지 않는다. 투자의사결정, 신용평가,
컴플라이언스 같은 민감 영역에서 LLM을 쓰려면 정확도 이상으로
**결론의 traceability와 감사추적**이 핵심 관리 포인트가 된다. 요컨대
LLM은 정보처리 비용을 한계 0에 수렴시키지만, 그 혜택을 생산적으로
전유하려면 데이터 → 결론 → 감사 파이프라인 전체를 재설계해야 한다.

---

## Q2. What are vibe coding and harness engineering, and what implications do they have for economics or finance?

Vibe coding은 Andrej Karpathy가 2025년 2월 제안한 개념으로, 개발자가
자연어로 의도만 전달하고 LLM이 생성한 코드를 한 줄씩 읽지 않은 채
"vibe가 맞으면" 수용해버리는 코딩 방식이다 — 문자 그대로 "fully give in
to the vibes". Harness engineering은 그 대척점이자 진화형으로, Mitchell
Hashimoto(2026)가 명명하고 OpenAI·Anthropic의 내부 사례로 체계화된
개념인데, 에이전트가 스스로 신뢰성 있게 일할 수 있도록 그 **주변 환경**
— AGENTS.md·CLAUDE.md 같은 에이전트-readable 문서, deterministic
linter, architectural test, context 관리 규약, 실패 시 자동 피드백 루프 —
을 설계하는 공학이다. 핵심 비유는 "말(LLM)이 빠르고 힘세니 우리가 할
일은 더 좋은 채찍(프롬프트)을 만드는 게 아니라, 마구(harness)와 마장
(trail)을 까는 것"이다. OpenAI가 3명의 엔지니어로 5개월 만에 100만 라인
코드베이스를 수동 코딩 없이 구축한 최근 사례는, 진짜 leverage가 모델의
크기가 아니라 **harness의 품질**에 있음을 보여준 경험적 근거다. 금융에
의 함의는 리스크 수준에 따라 계층적이다. 리서치 초안, Excel VBA 매크
로 리팩토링, 백테스팅 스크립트처럼 결과가 가역적이고 책임 영향이
제한적인 영역에서는 vibe coding이 생산성을 한 자릿수 배수로 끌어올린
다 — 필자도 외화운용실 Greeks 예측·시나리오 P&L 툴을 며칠 만에
시제품화한 경험이 있다. 그러나 P&L attribution 엔진, 리스크 한도
모니터링, 거래 booking 시스템 같은 **production 레이어**로 넘어오는
순간, vibe coding은 감사추적, 재현성, DORA·금감원 AI 가이드라인 대응
요건과 정면 충돌한다. 이 영역에서 진짜 leverage를 내는 건 harness다:
예컨대 Greeks 계산 엔진을 LLM 에이전트가 자율적으로 개정하되,
이전 버전과의 수치 일치성 테스트·회귀 테스트·단위 테스트를 harness에
하드코딩하여 변경이 안전할 때만 merge되는 구조다. 결국 금융업에서
vibe coding은 "이익이 크고 위험이 작은 주변부 혁신"을, harness
engineering은 "**감사가능하고 재현가능한 코어 시스템의 에이전트화**"를
가능케 한다. 둘은 선택지가 아니라 리스크 등급에 따라 선택되는 적용
레이어의 문제이며, 성숙한 금융기관은 동일 조직 안에서 두 모드를 명
시적으로 분리·운영해야 한다.

---

## Q3. In what ways does wiki-LLM improve on traditional RAG systems?

Karpathy가 2026년 4월 공개한 wiki-LLM 패턴(`llm-wiki.md`)은 전통
RAG 시스템을 크게 여섯 가지 차원에서 개선한다. 핵심 철학의 전환은
"매 쿼리마다 raw를 다시 검색"하는 방식에서, "LLM이 한 번 compile해
둔 구조화된 지식을 navigate"하는 방식으로 이동한 것이다.

**(1) Stateless → Stateful.** 전통 RAG은 매 쿼리마다 raw chunk를
재검색·재조합하므로 구조적으로 기억이 없다(stateless). 동일 질문을 열
번 해도 동일 chunk를 열 번 새로 가져와 답을 열 번 재생산한다. wiki-LLM
은 LLM이 사전에 synthesize해둔 structured markdown page를 탐색하므로
추론의 일관성과 재현성이 높고, 좋은 답변 자체가 새 page로 **file-back**
되어 시간이 갈수록 시스템이 더 똑똑해지는 compounding 특성을 갖는다.

**(2) Chunk fragmentation 해소.** 전통 RAG은 문서를 기계적 길이로
chunking하여 semantic window를 파편화시킨다 — 예컨대 가설 설명이
중간에서 잘리면 결론만 검색되어 해석이 왜곡되는 식이다. wiki-LLM은
개념 단위로 LLM이 한 번 synthesize한 뒤 저장하므로 각 page가 완결된
맥락을 갖는다.

**(3) 명시적 knowledge graph.** `[[wikilink]]` 기반 cross-reference가
YAML front matter의 `sources` 필드와 결합하여 **explicit provenance
graph**를 형성한다. 반면 전통 RAG의 출처 추적은 chunk id 수준에 머물
러, "이 주장이 어느 개념에서 파생됐는지" 개념 수준의 추적이 어렵다.
금융·규제 영역에서 traceability는 단순 편의가 아니라 요건이다.

**(4) Multi-hop reasoning.** "Tobit을 왜 쓰는가 → 종속변수가 censored
이기 때문이고 → FCD notional이 0인 기업이 다수이기 때문"과 같은
다단계 추론을, wiki의 link 구조가 자연스럽게 지원한다. RAG은 top-k
chunk의 bag-of-context 한계로 이런 연쇄 추론에 취약하다.

**(5) 인프라 단순성.** 개인/팀 규모(~100 articles, ~400K words)에서는
index.md + LLM context window만으로 retrieval이 충분하여, 벡터 DB 구축·
embedding drift 관리·chunking hyperparameter 튜닝이 모두 사라진다.
Graphify 측정에 따르면 동일 코퍼스에 대한 토큰 사용량이 전통 RAG 대비
약 1/71.5 수준으로 감소한다.

**(6) Lint operation.** 주기적 health check로 contradiction, orphan page,
stale claim, broken link를 결정론적으로 탐지한다. 이는 RAG이 구조적으로
제공할 수 없는 **불변식(invariant) 보장**이며, 본질적으로 Q2의 harness
engineering이 지식 레이어에 적용된 형태다. LLM의 비결정성에 의존하지
않고도 knowledge base의 품질을 기계적으로 강제할 수 있다는 점이
감사·규제 환경에서의 결정적 차별점이다.

**금융 적용 관점에서 본 실무적 함의.** 필자의 석사 논문 "Effect of
Exchange Rate Volatility on Derivatives Usage" 선행연구 관리에 Q4 랩
을 직접 구축해본 결과, wiki-LLM의 YAML provenance + lint invariant +
file-back 구조는 RAG보다 훨씬 자연스럽게 논문 작성 워크플로우와
정합된다. 특히 "Smith-Stulz(1985)의 어느 채널이 본 논문 H1의 이론적
근거인가" 같은 cross-reference 질문이 wiki에서는 한 번의 link traversal
로 해결되지만, chunk 기반 RAG에서는 여러 번의 top-k 검색과 수동 통합
이 필요하다.

---

## Q4. Replication Task — FX Derivatives wiki-LLM RAG Lab

### 결과물 위치
`fx_derivatives_rag_lab/` 디렉토리 전체 (본 zip에 포함).

### 설계 의도
교수님 제시 레포(`rag_lab/`)의 3-layer 아키텍처를 본인 석사논문 주제
**"Effect of Exchange Rate Volatility on Derivatives Usage"** 의 선행연구
관리용으로 재구현했다. 단순히 논문 아무거나 넣은 것이 아니라, 본인
thesis의 가설(H1~H3) 체계와 wiki가 직접 연결되도록 PageSpec을 설계
했다.

### 구조
```
fx_derivatives_rag_lab/
├── CLAUDE.md              # Harness layer (에이전트 제약)
├── raw/                   # 불변 source (7개 주요 논문 요약)
│   ├── smith_stulz_1985.md
│   ├── froot_scharfstein_stein_1993.md
│   ├── geczy_minton_schrand_1997.md
│   ├── allayannis_ofek_2001.md
│   ├── adam_2002.md
│   ├── bartram_brown_fehle_2009.md
│   ├── kim_park_2015_korean_firms.md
│   └── sources.json
├── wiki/                  # LLM이 생성·유지 (14개 seed page)
│   ├── index.md
│   ├── concepts/          (10개)
│   ├── papers/            (2개)
│   └── entities/          (2개)
├── schema/
│   └── pages.json         # PageSpec 정의
├── src/
│   ├── ingest.py          # routing + synthesis (2-pass)
│   ├── query.py           # shallow + deep + file-back
│   ├── lint.py            # 결정론적 invariant 검사
│   ├── rag_baseline.py    # 비교용 전통 RAG (TF-IDF)
│   └── utils.py
└── requirements.txt
```

### 3 Operations 구현 확인
1. **ingest**: `python -m src.ingest --source <id>`
   - Routing agent가 schema의 어느 page를 update할지 결정
   - Synthesis agent가 각 target page 본문을 기존+raw 합쳐 생성
   - YAML에 `sources` / `last_updated` 자동 기록
2. **query**: `python -m src.query "질문" --save`
   - Shallow: front-matter만 읽어 relevant slugs 선정
   - Deep: 선정 page 전문을 context로 answer 생성
   - `--save` 시 답변이 research_note page로 file-back
3. **lint**: `python -m src.lint`
   - missing_page / orphan / stale / broken_link / broken_provenance
     다섯 가지 invariant 체크 (API 없이도 실행)

### RAG baseline과의 비교 실험
`src/rag_baseline.py`는 동일 코퍼스에 TF-IDF 기반 전통 RAG을 구현했다.
동일 질문에 대한 두 시스템의 답변을 병치해보면 위 Q3에서 주장한 차이가
구체적으로 드러난다:

| 질문 | Traditional RAG | wiki-LLM |
|---|---|---|
| "왜 Tobit인가?" | Adam(2002) chunk 1-2개만 나옴 | [[probit-tobit-methodology]] page가 Adam + 국내문헌 + 방법론 전반을 통합 제공 |
| "Smith-Stulz의 어느 채널이 H1의 근거?" | 채널별로 조각난 chunk 여러개 | [[hedging-theory]]에서 3채널+underinvestment를 한 번에 navigate |
| "환변동성이 distress cost 채널로 어떻게 작용하나?" | 두 개념 chunk를 모델이 스스로 연결해야 함 | `distress-cost → hedging-theory → hypothesis-development` link traversal |

### Lint 실행 결과 (현 상태)
```
total issues: 3
  missing_page    3   # smith-cw, stulz-rm, froot-ka (저자 entity page 미작성)
```
orphan·stale·broken link 모두 0. 미작성 author entity는 **추후 ingest로
채워질 TODO**로 lint가 정확히 포착했다. 이것이 harness의 가치 —
사람이 일일이 체크하지 않아도 시스템 불변식을 자동 보장한다.

---

## Optional Challenge — Graphify

### Graphify란
Safi Shamsi가 Karpathy의 llm-wiki.md 발표 **48시간 후** 공개한 오픈소스
툴이다. Tree-sitter AST를 이용한 **결정론적** 코드 구조 추출(LLM 미사용)
과 병렬 Claude subagent를 이용한 **확률적** 의미 추출(문서·이미지·영상)을
결합해, 임의 폴더를 단 하나의 NetworkX 지식 그래프로 변환한다.
클러스터링에 Leiden community detection 알고리즘을 사용하며,
벡터 DB 없이 구조 자체로 navigation 한다는 점에서 wiki-LLM의 철학적
후계다.

### wiki-LLM에 무엇을 보완/추가하는가
wiki-LLM은 text 기반 human-readable frontend로는 강하지만, **관계의
구조적 확실성**이 약하다. "어느 개념이 어느 개념과 얼마나 연결되어
있는가"는 LLM이 추론한 wikilink의 품질에 전적으로 의존한다. Graphify는
여기에 세 가지 층을 더한다.

1. **결정론적 관계 추출**: 코드에서 imports/calls/defines 같은 AST 관계
   는 LLM 없이 100% 확실하게 추출된다. 토큰도 0, hallucination도 0.
   본 연구 코드베이스(Python 추정 스크립트, VBA→Python 포팅)에서 특히
   유효.
2. **confidence scoring & community detection**: 관계마다 EXTRACTED(100%
   확정) / INFERRED(LLM이 추론) 태그가 붙는다. Leiden 알고리즘이 자동으로
   개념 클러스터를 찾아줘 wiki가 성숙할수록 수작업 정리 부담이 감소한다.
   "God Nodes"(연결 중심성 최상위 노드) 식별은 논문 작성 시 **어떤 개념이
   문헌 전반에서 가장 영향력 있는 허브인가**를 객관적으로 보여준다 —
   본 랩의 경우 [[hedging-theory]]가 God Node로 나올 것이다.
3. **멀티모달**: PDF 원문, 발표 영상(Whisper 전사), 다이어그램 이미지
   (Vision) 모두 단일 그래프로 통합. 본 연구 맥락에서는 학회 발표 녹화,
   방법론 다이어그램 등을 직접 ingest 가능.

### wiki-LLM과의 역할 분담 (개인적 의견)
wiki-LLM은 **"사람이 읽는 설명 레이어"**, Graphify는 **"기계가 쓰는
구조 레이어"**. 두 시스템은 같은 raw 코퍼스를 공유하되 출력 형식이
상호보완적이다:
- wiki-LLM의 각 page 하단에 `graphify query "이 개념의 이웃 보여줘"`
  결과를 자동 임베드하면, 사람이 글을 읽으면서 그래프 이웃을 즉시 볼
  수 있다.
- Graphify의 community 클러스터를 wiki의 새 PageSpec으로 자동 제안하면,
  스키마가 자가 진화한다.

요컨대 Graphify는 wiki-LLM을 대체하지 않고, wiki-LLM의 최약점(구조적
확실성)을 보강하는 **backend graph layer**다. 두 시스템의 조합은
"Karpathy의 idea file" 한 장에서 시작된 반짝 트렌드가 아니라, 개인
지식관리(PKM)의 새로운 기본 아키텍처로 굳어질 가능성이 높다.
