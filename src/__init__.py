"""
FX Derivatives wiki-LLM RAG Lab
================================
Standard RAG · LightRAG · Karpathy Wiki 비교 실습 패키지

교수님의 rag_lab 구조를 본인 석사 논문
"Effect of Exchange Rate Volatility on Derivatives Usage"
선행연구 7편으로 재구현.

교수님 rag_lab.__init__과 동일한 import 인터페이스 제공:
    from src import EmbeddingEngine, StandardRAG, LightRAG, Evaluator
    from src import load_papers, chunk_text
    from src import llm_call, llm_call_json
"""
__version__ = "1.2.0"

# Standard RAG (교수님 원본)
from .embeddings import EmbeddingEngine
from .llm import llm_call, llm_call_json
from .utils import load_papers, chunk_text
from .standard_rag import StandardRAG, RAGResult

# LightRAG (교수님 원본)
from .lightrag import LightRAG, GraphIndex

# Evaluator (교수님 원본)
from .evaluate import Evaluator, EvalReport, EvalRow

# Karpathy Wiki (김소연 확장 — ingest/query/lint 3개 파일로 분할)
# from .ingest import ingest, ingest_all
# from .query import query as wiki_query
# from .lint import lint
# 위는 명시적 사용을 위해 import만 가능, __all__에는 공식 노출 안 함

__all__ = [
    # Standard RAG
    "EmbeddingEngine",
    "StandardRAG",
    "RAGResult",
    # LightRAG
    "LightRAG",
    "GraphIndex",
    # Evaluator
    "Evaluator",
    "EvalReport",
    "EvalRow",
    # Common
    "load_papers",
    "chunk_text",
    "llm_call",
    "llm_call_json",
]
