"""
query.py — wiki를 탐색해 자연어 질문에 답한다.

Pipeline:
    1. SHALLOW: wiki/index.md + 각 page의 front-matter만 읽어 관련 page 선별
    2. DEEP:    선별된 page 전문을 context로 합쳐 LLM에 답변 생성 요청
    3. FILE-BACK: 좋은 답변은 새 page(research_note)로 저장 가능 (--save)

traditional RAG과의 차이:
    - chunk-level embedding 검색이 아니라 **page-level structured navigation**
    - provenance가 YAML에 명시 → 규제/감사 friendly
    - 답변이 compound knowledge로 돌아와 wiki를 성장시킴
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
from pathlib import Path

from .utils import (
    WIKI_DIR, call_llm, iter_wiki_pages, read_markdown, write_markdown,
)


SHALLOW_SYSTEM = """You are the ROUTING-QUERY agent of a wiki-LLM.

Task: Given a user question and a list of wiki page titles/descriptions,
select up to 5 page slugs most likely to contain relevant information.

Return strict JSON: {"relevant_slugs": [...]}
"""


ANSWER_SYSTEM = """You are the ANSWER agent of a wiki-LLM for a master's thesis on
'Effect of Exchange Rate Volatility on Derivatives Usage'.

Rules:
- Answer in Korean (영문 전문용어 병기 OK).
- Ground every claim in the provided wiki pages; cite as [[slug]].
- If wiki pages do not contain sufficient info, explicitly say so —
  do NOT fabricate.
- If relevant, end with a "📎 본 논문과의 연결:" sentence.
- Keep it concise (아래 답변 길이는 질문 성격에 맞춰 조정).

QUERY
"""


def build_index() -> list[dict]:
    """wiki page front-matter만 읽어 routing index 구성."""
    index = []
    for p in iter_wiki_pages():
        meta, body = read_markdown(p)
        if not meta.get("slug"):
            continue
        index.append({
            "slug": meta["slug"],
            "title": meta.get("title", ""),
            "page_type": meta.get("page_type", ""),
            "sources": meta.get("sources", []),
            "first_lines": "\n".join(body.strip().splitlines()[:4]),
        })
    return index


def shallow_route(question: str, index: list[dict]) -> list[str]:
    user = (
        f"## Question\n{question}\n\n"
        f"## Wiki Index\n"
        f"```json\n{json.dumps(index, ensure_ascii=False, indent=2)}\n```"
    )
    resp = call_llm(system=SHALLOW_SYSTEM, user=user, max_tokens=500)
    try:
        data = json.loads(resp)
        return data.get("relevant_slugs", [])
    except json.JSONDecodeError:
        # fallback: 빈도 기반 매칭 (결정론적)
        kws = [w for w in question.split() if len(w) >= 2]
        hits = []
        for item in index:
            blob = (item["title"] + " " + item["first_lines"]).lower()
            score = sum(1 for kw in kws if kw.lower() in blob)
            if score:
                hits.append((score, item["slug"]))
        hits.sort(reverse=True)
        return [s for _, s in hits[:5]]


def deep_answer(question: str, slugs: list[str]) -> dict:
    from .utils import find_wiki_page
    pages_text_parts = []
    used = []
    for slug in slugs:
        p = find_wiki_page(slug)
        if p is None:
            continue
        meta, body = read_markdown(p)
        used.append({"slug": slug, "sources": meta.get("sources", [])})
        pages_text_parts.append(f"### [[{slug}]] — {meta.get('title','')}\n{body}")
    context = "\n\n---\n\n".join(pages_text_parts) or "(no relevant wiki pages)"
    user = f"## Question\n{question}\n\n## Wiki Pages\n{context}"
    ans = call_llm(system=ANSWER_SYSTEM, user=user, max_tokens=2000)
    return {"answer": ans, "used_pages": used}


def save_as_page(question: str, answer: str, used: list[dict]) -> Path:
    """좋은 답변을 new research_note wiki page로 저장 (file-back)."""
    import re
    slug_base = re.sub(r"[^a-zA-Z0-9가-힣]+", "-", question.strip())[:40].strip("-")
    slug = f"qa-{dt.date.today().isoformat()}-{slug_base}".lower()
    meta = {
        "slug": slug,
        "title": f"Q&A: {question[:80]}",
        "page_type": "research_note",
        "sources": sorted({s for u in used for s in u.get("sources", [])}),
        "derived_from_pages": [u["slug"] for u in used],
        "last_updated": dt.date.today().isoformat(),
        "tags": ["qa", "file-back"],
    }
    body = f"## 질문\n> {question}\n\n## 답변\n{answer}\n"
    out = WIKI_DIR / "concepts" / f"{slug}.md"
    write_markdown(out, meta, body)
    return out


def query(question: str, save: bool = False) -> dict:
    idx = build_index()
    slugs = shallow_route(question, idx)
    result = deep_answer(question, slugs)
    if save and result.get("answer"):
        path = save_as_page(question, result["answer"], result["used_pages"])
        result["saved_to"] = str(path)
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("question", help="질문")
    ap.add_argument("--save", action="store_true",
                    help="답변을 wiki에 새 page로 file-back")
    args = ap.parse_args()
    r = query(args.question, save=args.save)
    print("=" * 70)
    print("ANSWER")
    print("=" * 70)
    print(r["answer"])
    print()
    print("Used pages:", r["used_pages"])
    if "saved_to" in r:
        print("Saved to:", r["saved_to"])


if __name__ == "__main__":
    main()
