"""
임베딩 엔진 — 교수님 rag_lab.embeddings 스타일.

역할:
    - sentence-transformers로 텍스트를 384차원 벡터로 변환
    - FAISS로 코사인 유사도 기반 빠른 검색
    - 캐시(.cache/) 지원으로 중복 인코딩 방지

모델: all-MiniLM-L6-v2 (384-dim, 다국어 지원은 제한적이지만 영어/금융 텍스트 강함)
"""
from __future__ import annotations
import hashlib
import pickle
from pathlib import Path

import numpy as np

from . import config


class EmbeddingEngine:
    """
    sentence-transformers + FAISS 래퍼.

    사용법:
        >>> engine = EmbeddingEngine()
        >>> vecs = engine.encode(["text 1", "text 2"])
        >>> index = engine.build_index(vecs)
        >>> scores, indices = engine.search(index, "query", top_k=3)
    """

    def __init__(
        self,
        model_name: str = config.EMBEDDING_MODEL,
        cache_dir: Path = config.CACHE_DIR,
        verbose: bool = True,
    ):
        self.model_name = model_name
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.verbose = verbose
        self._model = None  # lazy load (import 시 sentence-transformers 로딩 지연 방지)

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            if self.verbose:
                print(f"[EmbeddingEngine] 모델 로딩: {self.model_name}")
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def encode(self, texts: list[str], use_cache: bool = True) -> np.ndarray:
        """
        텍스트 리스트를 (N, 384) 정규화된 벡터 배열로 변환.
        caller의 책임은 동일 세트를 반복해 인코딩하지 않도록 결과를 저장하는 것.
        내부적으로 content hash 기반 cache 사용.
        """
        if use_cache:
            key = hashlib.md5(
                (self.model_name + "||" + "|".join(texts)).encode("utf-8")
            ).hexdigest()
            cache_path = self.cache_dir / f"emb_{key}.pkl"
            if cache_path.exists():
                with cache_path.open("rb") as f:
                    return pickle.load(f)

        model = self._get_model()
        vecs = model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,   # 정규화 → 내적 = 코사인 유사도
            show_progress_bar=self.verbose and len(texts) > 16,
        ).astype("float32")

        if use_cache:
            with cache_path.open("wb") as f:
                pickle.dump(vecs, f)

        return vecs

    def build_index(self, embeddings: np.ndarray):
        """FAISS IndexFlatIP (내적 = 정규화 벡터의 코사인 유사도) 구축."""
        import faiss
        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(embeddings)
        return index

    def search(self, index, query: str, top_k: int = config.TOP_K):
        """
        질의를 인코딩하고 index에서 top-k 검색.

        Returns:
            (scores, indices) — 각각 (top_k,) 배열
        """
        qvec = self.encode([query], use_cache=False)
        scores, indices = index.search(qvec, top_k)
        # (1, k) shape → (k,)로 flatten
        return scores[0], indices[0]
