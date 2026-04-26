"""
ingest.py — Raw source를 wiki page로 compile한다.

Karpathy's wiki-LLM pattern의 첫 번째 operation.
Pipeline:
    1. ROUTING: LLM이 raw source를 훑고 어떤 wiki page를 업데이트해야 하는지 결정
    2. SYNTHESIS: 각 대상 page별로 기존 page + raw source를 합쳐 새 본문 작성
    3. WRITE: YAML front matter 갱신 (sources, last_updated) 및 저장

harness engineering 요소:
    - 모든 LLM 호출이 call_llm() 한 곳을 통과 → audit/log/rate-limit 가능
    - Schema(pages.json)가 hard constraint → LLM이 임의 페이지 생성 못함
    - Source provenance를 YAML에 강제 기록 → 재현성·설명책임
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from .utils import (
    WIKI_DIR, call_llm, find_wiki_page, load_schema, load_source,
    read_markdown, write_markdown,
)


ROUTING_SYSTEM = """You are the ROUTING agent of a wiki-LLM knowledge base.

Task: Given a newly ingested raw source and a schema of tracked pages,
decide WHICH existing wiki pages should be updated based on this source.

Return strict JSON with:
{
  "relevant_pages": [<list of slugs from the schema that this source informs>],
  "new_pages_suggested": [<list of {slug, title, page_type} objects for new pages to consider>]
}

Be selective. A single source typically updates 3-8 pages. Do not over-pick.
"""


SYNTHESIS_SYSTEM = """You are the SYNTHESIS agent of a wiki-LLM knowledge base
for a master's thesis on 'Effect of Exchange Rate Volatility on Derivatives Usage'.

Task: Update ONE wiki page by synthesizing:
    (a) the existing page content (may be empty), and
    (b) the newly ingested raw source.

Rules (hard constraints):
- Write in Korean with English financial terms in parentheses where helpful.
- Cite sources inline as (@source_id).
- Cross-reference related pages with [[slug]].
- Do NOT quote 15+ words verbatim from any source — always paraphrase.
- Preserve any existing content that is still accurate.
- If information conflicts with existing content, flag with "> ⚠️ 선행 주장과 불일치:".
- End with a short section "## 본 연구와의 연결" explaining how this concept
  relates to the master's thesis.
- Output ONLY the body of the page (no YAML front matter, no code fences).
"""


def route(source_id: str) -> dict:
    src_meta, src_body = load_source(source_id)
    schema = load_schema()
    schema_brief = [
        {"slug": p["slug"], "title": p["title"], "description": p["description"]}
        for p in (schema["concepts"] + schema.get("research_design_pages", []))
    ]
    user = (
        f"# Source: {source_id}\n"
        f"Title: {src_meta.get('title','')}\n\n"
        f"## Content\n{src_body}\n\n"
        f"## Schema (candidate pages)\n"
        f"```json\n{json.dumps(schema_brief, ensure_ascii=False, indent=2)}\n```"
    )
    resp = call_llm(
        system="ROUTING\n\n" + ROUTING_SYSTEM,
        user=user,
        max_tokens=1000,
    )
    try:
        return json.loads(resp)
    except json.JSONDecodeError:
        # LLM이 가끔 fence를 붙이는 경우 방어
        cleaned = resp.strip().strip("`").replace("json\n", "", 1)
        return json.loads(cleaned)


def synthesize_page(slug: str, source_id: str) -> None:
    """단일 wiki page를 새로 쓰거나 갱신한다."""
    schema = load_schema()
    all_specs = schema["concepts"] + schema.get("research_design_pages", []) \
        + schema.get("entities", [])
    spec = next((p for p in all_specs if p["slug"] == slug), None)
    if spec is None:
        print(f"  [skip] slug '{slug}' not in schema", file=sys.stderr)
        return

    page_type = spec.get("page_type", "concept")
    existing_path = find_wiki_page(slug)
    if existing_path is not None:
        existing_meta, existing_body = read_markdown(existing_path)
    else:
        existing_meta, existing_body = {}, ""

    src_meta, src_body = load_source(source_id)

    user = (
        f"# Target page spec\n"
        f"slug: {slug}\n"
        f"title: {spec['title']}\n"
        f"description: {spec.get('description','')}\n\n"
        f"# Existing page body (may be empty)\n{existing_body}\n\n"
        f"# Newly ingested source (@{source_id})\n"
        f"Title: {src_meta.get('title','')}\n"
        f"Authors: {src_meta.get('authors','')}\n"
        f"Year: {src_meta.get('year','')}\n\n"
        f"{src_body}\n"
    )
    new_body = call_llm(
        system="SYNTHESIS\n\n" + SYNTHESIS_SYSTEM,
        user=user,
        max_tokens=2500,
    )

    # merge sources list
    prev_sources = set(existing_meta.get("sources", []) or [])
    prev_sources.add(source_id)
    new_meta = {
        "slug": slug,
        "title": spec["title"],
        "page_type": page_type,
        "sources": sorted(prev_sources),
        "last_updated": dt.date.today().isoformat(),
    }
    if "tags" in existing_meta:
        new_meta["tags"] = existing_meta["tags"]

    subdir = {
        "concept": "concepts",
        "paper": "papers",
        "author": "entities",
        "data_source": "entities",
        "research_note": "concepts",
    }.get(page_type, "concepts")

    out_path = WIKI_DIR / subdir / f"{slug}.md"
    write_markdown(out_path, new_meta, new_body)
    print(f"  ✓ wrote {out_path.relative_to(WIKI_DIR.parent)}")


def ingest(source_id: str) -> None:
    print(f"[ingest] source = {source_id}")
    routing = route(source_id)
    targets = routing.get("relevant_pages", [])
    print(f"[route] {len(targets)} pages selected: {targets}")
    for slug in targets:
        synthesize_page(slug, source_id)
    print("[ingest] done.\n")


def ingest_all() -> None:
    from .utils import load_sources_index
    for s in load_sources_index()["sources"]:
        ingest(s["id"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", help="source id; omit to ingest all")
    args = ap.parse_args()
    if args.source:
        ingest(args.source)
    else:
        ingest_all()


if __name__ == "__main__":
    main()
