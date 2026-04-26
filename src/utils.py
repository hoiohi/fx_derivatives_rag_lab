"""
Common utilities for wiki-LLM RAG lab.
"""
from __future__ import annotations
import os
import re
import json
from pathlib import Path
from typing import Optional
import yaml

# ---------- Paths ----------
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"
WIKI_DIR = ROOT / "wiki"
SCHEMA_DIR = ROOT / "schema"


# ---------- Chunking (교수님 rag_lab.utils 호환 시그니처) ----------
def chunk_text(text: str, chunk_size: int = 2000, overlap: int = 200) -> list[str]:
    """
    문단 경계를 우선 존중하며 텍스트를 청크로 분할.

    Args:
        text: 입력 텍스트
        chunk_size: 최대 청크 크기 (문자 단위)
        overlap: 인접 청크 간 겹치는 문자 수 (문단 경계를 넘지 않도록 제한)

    Returns:
        청크 문자열 리스트
    """
    if not text:
        return []
    paras = re.split(r"\n\s*\n", text)
    chunks: list[str] = []
    buf: list[str] = []
    buflen = 0
    for para in paras:
        if buflen + len(para) > chunk_size and buf:
            chunks.append("\n\n".join(buf))
            # overlap: 마지막 문단을 다음 chunk의 시작으로 재사용
            if overlap > 0 and buf:
                carry = buf[-1][-overlap:] if len(buf[-1]) > overlap else buf[-1]
                buf = [carry]
                buflen = len(carry)
            else:
                buf, buflen = [], 0
        buf.append(para)
        buflen += len(para)
    if buf:
        chunks.append("\n\n".join(buf))
    return chunks


def load_papers() -> dict[str, str]:
    """
    raw/ 디렉토리의 논문 요약을 dict로 로드 — 교수님 rag_lab.utils.load_papers
    호환. 반환 형식: {source_id: body_text}

    YAML front matter는 제거하고 body만 반환 (Standard RAG가 청킹할 원본).
    """
    out: dict[str, str] = {}
    sources = load_sources_index()["sources"]
    for s in sources:
        meta, body = read_markdown(ROOT / s["path"])
        # 제목을 포함해서 context에 도움 되도록
        header = f"# {meta.get('title','')}\nAuthors: {meta.get('authors','')}\nYear: {meta.get('year','')}\n\n"
        out[s["id"]] = header + body
    return out


# ---------- YAML front matter I/O ----------
_FRONT_MATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)


def parse_markdown(text: str) -> tuple[dict, str]:
    """YAML front matter 파싱 → (metadata_dict, body)."""
    m = _FRONT_MATTER_RE.match(text)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    return meta, body


def dump_markdown(meta: dict, body: str) -> str:
    """(meta, body) → YAML front matter + body."""
    yaml_text = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).strip()
    return f"---\n{yaml_text}\n---\n\n{body.lstrip()}"


def read_markdown(path: Path) -> tuple[dict, str]:
    return parse_markdown(path.read_text(encoding="utf-8"))


def write_markdown(path: Path, meta: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump_markdown(meta, body), encoding="utf-8")


# ---------- Schema & sources ----------
def load_schema() -> dict:
    return json.loads((SCHEMA_DIR / "pages.json").read_text(encoding="utf-8"))


def load_sources_index() -> dict:
    return json.loads((RAW_DIR / "sources.json").read_text(encoding="utf-8"))


def load_source(source_id: str) -> tuple[dict, str]:
    sources = load_sources_index()["sources"]
    entry = next((s for s in sources if s["id"] == source_id), None)
    if entry is None:
        raise KeyError(f"Source '{source_id}' not found in sources.json")
    return read_markdown(ROOT / entry["path"])


# ---------- LLM call wrapper ----------
# 구현은 llm.py로 이전됨. 기존 코드 호환을 위한 얇은 shim만 유지.

def _anthropic_available() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def _openai_available() -> bool:
    return bool(os.getenv("OPENAI_API_KEY"))


def _active_provider() -> str:
    from .llm import _active_provider as _p
    return _p()


def call_llm(system: str, user: str, max_tokens: int = 2000) -> str:
    """
    Backward-compat wrapper. 신규 코드는 src.llm.llm_call 직접 사용 권장.
    기존 ingest/query 코드가 이 함수명을 사용하므로 유지한다.
    """
    from .llm import llm_call
    return llm_call(prompt=user, system=system, max_tokens=max_tokens)


def _mock_llm_response(system: str, user: str) -> str:
    """Deprecated — src.llm._mock_response 대체."""
    from .llm import _mock_response
    return _mock_response(system, user)


# ---------- Wiki scanning ----------
def iter_wiki_pages():
    for p in WIKI_DIR.rglob("*.md"):
        if p.name == "index.md":
            continue
        yield p


def find_wiki_page(slug: str) -> Optional[Path]:
    for p in iter_wiki_pages():
        meta, _ = read_markdown(p)
        if meta.get("slug") == slug:
            return p
    return None
