"""
Method 1: Standard RAG
======================
가장 기본적인 RAG 파이프라인

    문서 → 청킹 → 임베딩 → FAISS 인덱스 → 쿼리 시 검색 → LLM 생성

장점: 빠른 구축, 대규모 확장 가능
단점: 청크가 문맥을 잃음, 매 쿼리마다 지식을 재발견

구조는 교수님 rag_lab.standard_rag의 StandardRAG 클래스와 동일.
본 제출물에서는 김소연의 환율변동성-파생사용 선행연구 7편을 코퍼스로 사용.
"""
from __future__ import annotations
import time
from dataclasses import dataclass

from .embeddings import EmbeddingEngine
from .llm import llm_call
from .utils import chunk_text
from .config import TOP_K, CHUNK_SIZE, CHUNK_OVERLAP


@dataclass
class RAGResult:
    """RAG 검색+생성 결과 (교수님 rag_lab의 RAGResult와 동일)."""
    answer: str
    retrieval_time: float
    generation_time: float
    total_time: float
    chunks_retrieved: int
    sources: list[str]
    context_length: int


class StandardRAG:
    """
    Standard RAG: Chunk → Embed → Retrieve → Generate.

    동작 원리:
    ┌─────────┐    ┌──────────┐    ┌───────────┐
    │  문서들 │───►│   청킹    │───►│   임베딩   │
    └─────────┘    └──────────┘    └─────┬─────┘
                                         │
                                   ┌─────▼─────┐
                                   │FAISS 인덱스│
                                   └─────┬─────┘
                                         │
    ┌─────────┐    ┌──────────┐    ┌─────▼─────┐
    │  답변   │◄───│   LLM    │◄───│   검색    │◄── 질문
    └─────────┘    └──────────┘    └───────────┘

    사용법:
        >>> from src import EmbeddingEngine, StandardRAG, load_papers
        >>> engine = EmbeddingEngine()
        >>> papers = load_papers()
        >>> rag = StandardRAG(papers, engine)
        >>> result = rag.query("왜 Tobit을 사용하는가?")
        >>> print(result.answer)
    """

    def __init__(
        self,
        papers: dict[str, str],
        engine: EmbeddingEngine,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
        verbose: bool = True,
    ):
        self.name = "Standard RAG"
        self.engine = engine
        self.verbose = verbose
        self.chunks: list[str] = []
        self.chunk_sources: list[str] = []
        self.index = None
        self._build(papers, chunk_size, chunk_overlap)

    def _build(self, papers: dict[str, str], chunk_size: int, overlap: int):
        """인덱스 구축: 청킹 → 임베딩 → FAISS."""
        if self.verbose:
            print(f"[{self.name}] {len(papers)}편 논문 청킹 중...")
        for name, text in papers.items():
            chunks = chunk_text(text, chunk_size, overlap)
            self.chunks.extend(chunks)
            self.chunk_sources.extend([name] * len(chunks))
        if self.verbose:
            print(f"  → {len(self.chunks)}개 청크 생성")
            print(f"[{self.name}] 임베딩 생성 중...")
        embeddings = self.engine.encode(self.chunks)
        self.index = self.engine.build_index(embeddings)
        if self.verbose:
            print(f"  → FAISS 인덱스 구축 완료 ({self.index.ntotal} 벡터)")

    def _search(self, question: str, top_k: int):
        """FAISS search 결과 shape 방어 (1D 보장)."""
        import numpy as np
        scores, indices = self.engine.search(self.index, question, top_k)
        scores = np.asarray(scores).reshape(-1)
        indices = np.asarray(indices).reshape(-1)
        return scores, indices

    def query(self, question: str, top_k: int = TOP_K) -> RAGResult:
        """질문에 대해 관련 청크를 검색하고 LLM으로 답변을 생성."""
        # 1. 검색
        t0 = time.time()
        scores, indices = self._search(question, top_k)
        context_parts = []
        sources = set()
        for score, idx in zip(scores, indices):
            chunk = self.chunks[int(idx)]
            src = self.chunk_sources[int(idx)]
            sources.add(src)
            context_parts.append(f"[출처: {src}, 유사도: {float(score):.3f}]\n{chunk}")
        context = "\n\n---\n\n".join(context_parts)
        retrieval_time = time.time() - t0

        # 2. 생성
        t1 = time.time()
        answer = llm_call(
            prompt=(
                f"다음 검색된 문단들을 참고하여 질문에 답하세요.\n\n"
                f"질문: {question}\n\n"
                f"검색된 문단:\n{context}\n\n"
                f"구체적인 내용과 출처를 인용하여 답변하세요. 답변은 한국어로."
            ),
            system=(
                "You are a research assistant specializing in corporate finance "
                "and risk management. Answer based ONLY on the provided passages. "
                "Cite sources when possible."
            ),
        )
        generation_time = time.time() - t1

        return RAGResult(
            answer=answer,
            retrieval_time=retrieval_time,
            generation_time=generation_time,
            total_time=retrieval_time + generation_time,
            chunks_retrieved=top_k,
            sources=sorted(sources),
            context_length=len(context),
        )

    def retrieve_only(self, question: str, top_k: int = TOP_K) -> list[dict]:
        """LLM 생성 없이 검색 결과만 반환 (디버깅/학습용)."""
        scores, indices = self._search(question, top_k)
        results = []
        for score, idx in zip(scores, indices):
            results.append({
                "chunk": self.chunks[int(idx)],
                "source": self.chunk_sources[int(idx)],
                "score": float(score),
            })
        return results
