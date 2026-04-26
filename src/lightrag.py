"""
Method 2: LightRAG (Simplified)
================================
Graph-augmented Retrieval-Augmented Generation

진짜 LightRAG (Guo, Li, Xia et al. 2024 "LightRAG: Simple and Fast Retrieval-
Augmented Generation")의 핵심 아이디어를 교육 목적으로 단순화한 구현.

핵심 발상 — Standard RAG의 chunk 파편화 문제를 entity-relation graph로 보완:
    1) 각 청크에서 핵심 entity를 LLM으로 추출
    2) 같은 청크에 함께 등장한 entity끼리 edge 연결 → graph 구축
    3) 검색 시 dual-level:
       - low-level: 질문 entity와 매칭되는 청크 탐색
       - high-level: 매칭 entity의 그래프 이웃까지 확장 → 관련 청크 추가

원본 LightRAG 대비 단순화 사항:
    - Entity types을 미리 정의 (CONCEPT/PERSON/PAPER/METHOD/COUNTRY)
    - Embedding-based entity matching 대신 lexical matching 사용
    - Hierarchical retrieval은 1-hop 이웃까지만 확장
    - 점진적 업데이트(incremental indexing)는 미구현

본 구현이 보여주는 것:
    - Standard RAG보다 풍부한 source 다양성 (entity 그래프로 청크 간 다리)
    - wiki-LLM보다 약한 stateful compounding (rebuilt every session)
    - "graph 기반 RAG"이 chunk 기반 RAG과 wiki-LLM의 중간 지대
"""
from __future__ import annotations
import json
import re
import time
from collections import defaultdict
from dataclasses import dataclass, field

from .embeddings import EmbeddingEngine
from .llm import llm_call, llm_call_json
from .standard_rag import RAGResult
from .utils import chunk_text
from .config import TOP_K, CHUNK_SIZE, CHUNK_OVERLAP


ENTITY_EXTRACTION_SYSTEM = """You are an entity extraction agent for a financial
research RAG system. Given a text passage about hedging / derivatives / corporate
finance research, extract the most important entities.

Categories:
- CONCEPT: theories, mechanisms, hypotheses (e.g., "tax convexity", "underinvestment")
- PERSON: author names (e.g., "Smith", "Stulz", "Froot")
- PAPER: paper references (e.g., "Smith-Stulz 1985", "FSS 1993")
- METHOD: econometric methods (e.g., "Tobit", "Probit", "GARCH")
- COUNTRY: country/market references (e.g., "Korea", "US", "KOSPI")

Return strict JSON: {"entities": [{"name": ..., "type": ...}, ...]}
Maximum 8 entities per passage. Names should be normalized lowercase, no quotes.
"""


@dataclass
class GraphIndex:
    """LightRAG의 핵심 자료구조."""
    entity_to_chunks: dict[str, set[int]] = field(default_factory=lambda: defaultdict(set))
    chunk_to_entities: dict[int, set[str]] = field(default_factory=lambda: defaultdict(set))
    cooccurrence: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    entity_type: dict[str, str] = field(default_factory=dict)

    def add_chunk_entities(self, chunk_idx: int, entities: list[dict]):
        for ent in entities:
            name = ent["name"].strip().lower()
            etype = ent.get("type", "CONCEPT")
            if not name:
                continue
            self.entity_to_chunks[name].add(chunk_idx)
            self.chunk_to_entities[chunk_idx].add(name)
            self.entity_type[name] = etype
        # 같은 청크 entity끼리 edge
        ents_in_chunk = list(self.chunk_to_entities[chunk_idx])
        for i, a in enumerate(ents_in_chunk):
            for b in ents_in_chunk[i + 1:]:
                self.cooccurrence[a].add(b)
                self.cooccurrence[b].add(a)

    def neighbors(self, entity: str) -> set[str]:
        return self.cooccurrence.get(entity.lower(), set())

    def stats(self) -> dict:
        return {
            "n_entities": len(self.entity_to_chunks),
            "n_chunks": len(self.chunk_to_entities),
            "n_edges": sum(len(v) for v in self.cooccurrence.values()) // 2,
            "type_distribution": {
                t: sum(1 for v in self.entity_type.values() if v == t)
                for t in {"CONCEPT", "PERSON", "PAPER", "METHOD", "COUNTRY"}
            },
        }


class LightRAG:
    """
    LightRAG (Simplified) — Graph-augmented retrieval.

    동작 원리:
        구축: 청킹 → 청크별 entity 추출 (LLM) → entity-chunk 인덱스 + 그래프
        검색: 질문의 entity 추출 → low-level (직접 매칭 청크)
              + high-level (이웃 entity의 청크) → 통합 → LLM 생성
    """

    def __init__(
        self,
        papers: dict[str, str],
        engine: EmbeddingEngine | None = None,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
        verbose: bool = True,
    ):
        self.name = "LightRAG (simplified)"
        self.engine = engine          # 의미 매칭 fallback용 (선택적)
        self.chunks: list[str] = []
        self.chunk_sources: list[str] = []
        self.graph = GraphIndex()
        self.verbose = verbose
        self._build(papers, chunk_size, chunk_overlap)

    def _build(self, papers: dict[str, str], chunk_size: int, overlap: int):
        if self.verbose:
            print(f"[{self.name}] {len(papers)}편 논문 청킹 중...")
        for name, text in papers.items():
            chs = chunk_text(text, chunk_size, overlap)
            self.chunks.extend(chs)
            self.chunk_sources.extend([name] * len(chs))
        if self.verbose:
            print(f"  → {len(self.chunks)}개 청크 생성")
            print(f"[{self.name}] entity 추출 + 그래프 구축 중...")
        for i, chunk in enumerate(self.chunks):
            entities = self._extract_entities(chunk)
            self.graph.add_chunk_entities(i, entities)
        if self.verbose:
            stats = self.graph.stats()
            print(f"  → entity {stats['n_entities']}개, edge {stats['n_edges']}개")

    def _extract_entities(self, text: str) -> list[dict]:
        """LLM으로 entity 추출. 실패 시 빈 리스트로 graceful degrade."""
        # text가 너무 길면 앞 1500자만 (LLM 입력 제한)
        sample = text[:1500]
        try:
            data = llm_call_json(
                prompt=f"Passage:\n{sample}\n\nExtract entities.",
                system=ENTITY_EXTRACTION_SYSTEM,
                max_tokens=600,
            )
            ents = data.get("entities", [])
            if not isinstance(ents, list):
                return []
            # 안전 필터링
            return [e for e in ents if isinstance(e, dict) and "name" in e][:8]
        except Exception as e:
            if self.verbose:
                print(f"    [extract_entities 실패, fallback heuristic 사용] {e}")
            return self._fallback_entity_extraction(text)

    @staticmethod
    def _fallback_entity_extraction(text: str) -> list[dict]:
        """
        LLM 호출 실패 시 휴리스틱 추출 (저자명 / 자주 등장하는 method 키워드).
        Mock mode에서도 그래프가 구축되도록 보장.
        """
        ents = []
        # PERSON/PAPER (대문자 시작 단어 + 연도)
        for m in re.finditer(r"([A-Z][a-z]+(?:[-\s][A-Z][a-z]+)?)\s*(?:\(|et al\.|\d{4})", text):
            ents.append({"name": m.group(1).lower(), "type": "PERSON"})
        # METHOD 키워드
        for kw in ["tobit", "probit", "ols", "garch", "iv", "did"]:
            if kw in text.lower():
                ents.append({"name": kw, "type": "METHOD"})
        # CONCEPT 키워드
        for kw in ["distress", "convexity", "underinvestment", "hedging", "exposure"]:
            if kw in text.lower():
                ents.append({"name": kw, "type": "CONCEPT"})
        # dedupe
        seen = set()
        out = []
        for e in ents:
            key = (e["name"], e["type"])
            if key in seen:
                continue
            seen.add(key)
            out.append(e)
        return out[:8]

    def _query_entities(self, question: str) -> list[str]:
        """질문에서 entity 추출 — 기존 graph entity와 매칭."""
        # 빠르게 hueristic 매칭: graph 안의 entity name이 question에 등장하는지
        q = question.lower()
        matched = [e for e in self.graph.entity_to_chunks if e in q]
        if matched:
            return matched
        # fallback: LLM 추출
        try:
            data = llm_call_json(
                prompt=f"Question:\n{question}\n\nExtract entities relevant to this question.",
                system=ENTITY_EXTRACTION_SYSTEM,
                max_tokens=300,
            )
            return [e["name"].strip().lower() for e in data.get("entities", []) if "name" in e]
        except Exception:
            # 키워드 분리
            return [w for w in re.findall(r"[가-힣A-Za-z]{2,}", q) if w in self.graph.entity_to_chunks]

    def query(self, question: str, top_k: int = TOP_K) -> RAGResult:
        """Dual-level retrieval + LLM 생성."""
        t0 = time.time()
        q_entities = self._query_entities(question)

        # low-level: 직접 매칭 청크
        low_chunks: set[int] = set()
        for ent in q_entities:
            low_chunks.update(self.graph.entity_to_chunks.get(ent, set()))

        # high-level: 1-hop 이웃 entity의 청크
        high_chunks: set[int] = set()
        for ent in q_entities:
            for nb in self.graph.neighbors(ent):
                high_chunks.update(self.graph.entity_to_chunks.get(nb, set()))
        high_chunks -= low_chunks

        # 합쳐서 top_k 선택 — low 우선, 부족하면 high에서 채움
        ordered = list(low_chunks) + list(high_chunks)
        selected = ordered[:top_k] if ordered else list(range(min(top_k, len(self.chunks))))

        context_parts = []
        sources = set()
        for idx in selected:
            chunk = self.chunks[idx]
            src = self.chunk_sources[idx]
            sources.add(src)
            level = "low" if idx in low_chunks else "high"
            context_parts.append(f"[출처: {src} / {level}-level]\n{chunk}")
        context = "\n\n---\n\n".join(context_parts)
        retrieval_time = time.time() - t0

        t1 = time.time()
        answer = llm_call(
            prompt=(
                f"질문에 대해 다음 entity-graph 기반으로 검색된 문단들을 참고해 답하세요.\n\n"
                f"질문: {question}\n\n"
                f"질문에서 추출된 entity: {q_entities or '(없음 — fallback retrieval)'}\n\n"
                f"검색된 문단:\n{context}\n\n"
                f"답변은 한국어로, 출처와 entity 연결을 명시해주세요."
            ),
            system=(
                "You are a research assistant. Use the provided graph-retrieved "
                "passages and entities to answer concisely."
            ),
        )
        generation_time = time.time() - t1

        return RAGResult(
            answer=answer,
            retrieval_time=retrieval_time,
            generation_time=generation_time,
            total_time=retrieval_time + generation_time,
            chunks_retrieved=len(selected),
            sources=sorted(sources),
            context_length=len(context),
        )

    def explain_retrieval(self, question: str) -> dict:
        """retrieval의 entity-level trace를 반환 (디버깅·교육용)."""
        q_entities = self._query_entities(question)
        low_chunks = set()
        for ent in q_entities:
            low_chunks.update(self.graph.entity_to_chunks.get(ent, set()))
        high_chunks = set()
        neighbor_map = {}
        for ent in q_entities:
            nbs = self.graph.neighbors(ent)
            neighbor_map[ent] = list(nbs)[:5]
            for nb in nbs:
                high_chunks.update(self.graph.entity_to_chunks.get(nb, set()))
        high_chunks -= low_chunks
        return {
            "question": question,
            "matched_entities": q_entities,
            "neighbors_per_entity": neighbor_map,
            "low_level_chunks": sorted(low_chunks),
            "high_level_chunks": sorted(high_chunks),
            "sources_low": sorted({self.chunk_sources[i] for i in low_chunks}),
            "sources_high": sorted({self.chunk_sources[i] for i in high_chunks}),
        }
