# CLAUDE.md — FX Derivatives RAG Lab Schema

> 본 파일은 **harness engineering** 레이어에 해당한다. LLM 에이전트가
> 본 레포지토리에서 어떻게 동작해야 하는지를 규정한다.
> (Karpathy's llm-wiki.md 패턴 중 **Schema layer**)

## 프로젝트 목적

김소연의 석사 논문
**"Effect of Exchange Rate Volatility on Derivatives Usage"**
의 선행연구 관리용 **wiki-LLM 지식베이스**이다.

이 레포는 다음 두 가지 기능을 수행한다:
1. 선행연구·개념·방법론을 structured markdown wiki로 compile.
2. 논문 작성 과정에서 생기는 질문들에 대해 wiki 기반으로 답변하고,
   답변 자체를 다시 wiki에 file-back.

## 3-Layer Architecture

```
raw/          ← 불변의 원본 (논문 요약, 정책자료)
  └─ 사람이 읽고 편집
wiki/         ← LLM이 생성/유지하는 interlinked markdown
  ├─ concepts/    개념 페이지
  ├─ papers/      논문별 페이지
  └─ entities/    저자·데이터소스 등 엔티티
schema/       ← LLM이 지켜야 할 계약 (Schema layer)
  └─ pages.json   추적할 PageSpec 목록
```

## 3 Operations

### 1. Ingest
새 source를 `raw/`에 추가한 뒤 `python -m src.ingest --source <id>` 실행.
LLM이 해당 source를 읽고 관련된 wiki page 10~15개를 갱신한다.
Routing(어느 page를 업데이트할지) + Synthesis(내용 통합) 2단계로 호출.

### 2. Query
`python -m src.query "질문"` — wiki를 탐색해 답변.
- 먼저 `wiki/index.md`에서 관련 page 선별(cheap).
- 선별된 page 전문을 context로 로드(deep).
- Source 공급자(provenance)를 YAML front matter에서 추적.
- **좋은 답변은 새 wiki page로 file-back 가능**.

### 3. Lint
`python -m src.lint` — wiki 건강검진:
- Orphan page (들어오는 링크 없는 page) 탐지
- Contradiction (서로 충돌하는 주장) 탐지
- Stale claim (source 갱신 후 미반영) 탐지
- Missing PageSpec (schema에는 있는데 page 없음) 탐지

## 규약 (Conventions)

### YAML Front Matter (모든 wiki page 필수)
```yaml
---
slug: page-slug
title: Human Readable Title
page_type: concept | paper | entity | research_note
sources: [list of source ids that contributed]
last_updated: YYYY-MM-DD
tags: [optional tags]
---
```

### Cross-Reference
- Page 간 참조는 `[[slug]]` 형식 사용 (Obsidian 호환).
- Raw source 인용은 `(@source_id)` 형식.

### 작성 스타일
- 한국어 기반, 전문용어는 영문 병기 (예: 재무곤경비용 financial distress cost).
- 수식은 LaTeX (`$...$`, `$$...$$`).
- 각 page는 **"핵심 논지 → 메커니즘 → 실증 예측 → 본 논문과의 연결"**
  구조를 가급적 준수.

## 금지사항 (Hard Constraints)

1. **Hallucination 금지**: 어떤 주장도 `sources:` 목록의 raw source에서
   확인 가능해야 함. 불확실하면 "[확인 필요]" 태그 표시.
2. **원문 대량인용 금지**: source에서 15단어 이상 직접인용 금지.
   반드시 본인 말로 재구성 (copyright).
3. **본 논문의 결과를 사전 확정하지 말 것**: 아직 데이터 분석 완료 전이므로
   hypothesis는 열어둘 것.
4. **날짜 위조 금지**: 인용하는 논문 연도는 raw의 YAML과 일치.
