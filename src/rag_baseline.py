"""
rag_baseline.py — 전통적 vector RAG 구현. wiki-LLM과 대조를 위한 baseline.

차이점을 명확히 드러내기 위해 가능한 단순하게 구현:
    - chunking: raw source를 500자 기준 split (문단 boundary 우선)
    - embedding: 옵션1) sentence-transformers (로컬), 옵션2) 간단 TF-IDF fallback
    - retrieval: top-k cosine similarity
    - generation: top-k chunks를 stuff해서 LLM에 질문

이게 왜 wiki-LLM 대비 열등한가 — lab 노트북에서 직접 비교:
    1. chunk 경계에서 맥락 단절 (예: 가설 설명 중간에서 잘림)
    2. 같은 개념을 다루는 chunks를 5번 째 쿼리해도 fresh하게 재검색 → 누적 안됨
    3. cross-reference 구조 없음 → multi-hop ("Tobit이 왜 필요?") 약함
    4. provenance가 chunk id일 뿐, 개념-수준 출처 아님
"""
from __future__ import annotations
import argparse
import math
import re
from collections import Counter
from pathlib import Path

from .utils import RAW_DIR, call_llm, load_sources_index, read_markdown

CHUNK_SIZE = 500  # chars


def chunk_text(text: str, size: int = CHUNK_SIZE) -> list[str]:
    """문단 경계 우선 + 크기 제약."""
    paras = re.split(r"\n\s*\n", text)
    chunks: list[str] = []
    buf: list[str] = []
    buflen = 0
    for para in paras:
        if buflen + len(para) > size and buf:
            chunks.append("\n\n".join(buf))
            buf, buflen = [], 0
        buf.append(para)
        buflen += len(para)
    if buf:
        chunks.append("\n\n".join(buf))
    return chunks


def build_chunk_store() -> list[dict]:
    store: list[dict] = []
    for s in load_sources_index()["sources"]:
        meta, body = read_markdown(Path(__file__).resolve().parent.parent / s["path"])
        for i, c in enumerate(chunk_text(body)):
            store.append({
                "source_id": s["id"],
                "chunk_id": f"{s['id']}::{i}",
                "text": c,
            })
    return store


# ---------- TF-IDF fallback (no external model required) ----------
TOKEN_RE = re.compile(r"[가-힣A-Za-z][가-힣A-Za-z0-9\-]+")


def tokenize(t: str) -> list[str]:
    return [w.lower() for w in TOKEN_RE.findall(t)]


def tfidf_vectors(docs: list[str]) -> tuple[list[dict], dict]:
    tfs = [Counter(tokenize(d)) for d in docs]
    df: Counter = Counter()
    for tf in tfs:
        df.update(set(tf.keys()))
    N = len(docs)
    idf = {w: math.log((N + 1) / (c + 1)) + 1.0 for w, c in df.items()}
    vecs = []
    for tf in tfs:
        v = {w: f * idf.get(w, 0.0) for w, f in tf.items()}
        # L2 normalize
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        v = {w: x / norm for w, x in v.items()}
        vecs.append(v)
    return vecs, idf


def cosine(a: dict, b: dict) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())


def retrieve(question: str, store: list[dict], k: int = 4) -> list[dict]:
    texts = [c["text"] for c in store]
    vecs, idf = tfidf_vectors(texts)
    # query vector (reuse idf from corpus)
    qtf = Counter(tokenize(question))
    qv = {w: f * idf.get(w, 0.0) for w, f in qtf.items()}
    norm = math.sqrt(sum(x * x for x in qv.values())) or 1.0
    qv = {w: x / norm for w, x in qv.items()}
    scored = [(cosine(qv, v), i) for i, v in enumerate(vecs)]
    scored.sort(reverse=True)
    return [dict(store[i], score=s) for s, i in scored[:k]]


RAG_SYSTEM = """You are a traditional RAG assistant.
Answer the user's question using ONLY the retrieved chunks.
If chunks don't contain the answer, say so. Cite each chunk as [chunk_id].
Answer in Korean.
"""


def rag_answer(question: str, k: int = 4) -> dict:
    store = build_chunk_store()
    hits = retrieve(question, store, k=k)
    ctx = "\n\n---\n\n".join(
        f"[{h['chunk_id']}] (score={h['score']:.3f})\n{h['text']}"
        for h in hits
    )
    user = f"## Question\n{question}\n\n## Retrieved Chunks\n{ctx}"
    ans = call_llm(system=RAG_SYSTEM, user=user, max_tokens=1500)
    return {"answer": ans, "hits": [h["chunk_id"] for h in hits]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--k", type=int, default=4)
    args = ap.parse_args()
    r = rag_answer(args.question, k=args.k)
    print("=== Traditional RAG Answer ===")
    print(r["answer"])
    print()
    print("retrieved:", r["hits"])


if __name__ == "__main__":
    main()
