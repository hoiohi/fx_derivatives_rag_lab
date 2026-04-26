"""
lint.py — wiki 건강검진 (Karpathy's 3rd operation)

Checks:
    1. schema에 정의된 PageSpec 중 아직 page가 없는 것 (missing_page)
    2. 들어오는 [[link]]가 없는 고아 페이지 (orphan)
    3. source 갱신 이후 미반영인 page (stale)   — last_updated 비교
    4. sources 필드가 비어있거나 raw/와 불일치 (broken_provenance)
    5. LLM semantic check (선택): contradiction 탐지

deterministic check 4개는 API 없이 수행 가능하다는 점이 중요.
이것이 바로 **harness**: LLM의 비결정성에 의존하지 않고도 불변식을 강제.
"""
from __future__ import annotations
import re
import datetime as dt
from pathlib import Path

from .utils import (
    WIKI_DIR, iter_wiki_pages, load_schema, load_sources_index,
    read_markdown, find_wiki_page,
)


WIKILINK_RE = re.compile(r"\[\[([a-z0-9\-]+)\]\]")


def check_missing_pages() -> list[dict]:
    schema = load_schema()
    all_specs = (schema["concepts"] + schema.get("research_design_pages", [])
                 + schema.get("entities", []))
    missing = []
    for spec in all_specs:
        if find_wiki_page(spec["slug"]) is None:
            missing.append({
                "type": "missing_page",
                "slug": spec["slug"],
                "title": spec["title"],
            })
    return missing


def check_orphans() -> list[dict]:
    links_into: dict[str, int] = {}
    all_slugs: set[str] = set()
    for p in iter_wiki_pages():
        meta, body = read_markdown(p)
        slug = meta.get("slug")
        if slug:
            all_slugs.add(slug)
        for m in WIKILINK_RE.finditer(body):
            target = m.group(1)
            links_into[target] = links_into.get(target, 0) + 1
    return [
        {"type": "orphan", "slug": s, "incoming_links": 0}
        for s in sorted(all_slugs) if links_into.get(s, 0) == 0
    ]


def check_broken_wikilinks() -> list[dict]:
    all_slugs = set()
    links = []
    for p in iter_wiki_pages():
        meta, body = read_markdown(p)
        if meta.get("slug"):
            all_slugs.add(meta["slug"])
        for m in WIKILINK_RE.finditer(body):
            links.append((meta.get("slug", "?"), m.group(1)))
    broken = []
    for src, tgt in links:
        if tgt not in all_slugs:
            broken.append({
                "type": "broken_link",
                "from": src,
                "to": tgt,
            })
    return broken


def check_stale() -> list[dict]:
    """raw source의 ingested_at보다 wiki page의 last_updated가 앞서면 stale."""
    sources = load_sources_index()["sources"]
    src_dates: dict[str, str] = {}
    for s in sources:
        meta, _ = read_markdown(Path(__file__).resolve().parent.parent / s["path"])
        d = meta.get("ingested_at")
        if d:
            src_dates[s["id"]] = str(d)
    stale = []
    for p in iter_wiki_pages():
        meta, _ = read_markdown(p)
        lu = str(meta.get("last_updated", ""))
        for sid in meta.get("sources", []) or []:
            sd = src_dates.get(sid, "")
            if sd and lu and sd > lu:
                stale.append({
                    "type": "stale",
                    "slug": meta.get("slug"),
                    "source": sid,
                    "source_updated": sd,
                    "page_updated": lu,
                })
    return stale


def check_broken_provenance() -> list[dict]:
    sources = {s["id"] for s in load_sources_index()["sources"]}
    issues = []
    for p in iter_wiki_pages():
        meta, _ = read_markdown(p)
        page_sources = meta.get("sources", []) or []
        for sid in page_sources:
            if sid not in sources:
                issues.append({
                    "type": "broken_provenance",
                    "slug": meta.get("slug"),
                    "unknown_source_id": sid,
                })
        if not page_sources and meta.get("page_type") in ("concept", "paper"):
            issues.append({
                "type": "empty_provenance",
                "slug": meta.get("slug"),
            })
    return issues


def lint() -> dict:
    issues = (check_missing_pages()
              + check_orphans()
              + check_broken_wikilinks()
              + check_stale()
              + check_broken_provenance())
    by_type: dict[str, int] = {}
    for i in issues:
        by_type[i["type"]] = by_type.get(i["type"], 0) + 1
    return {"count": len(issues), "by_type": by_type, "issues": issues}


def main() -> None:
    r = lint()
    print(f"📋 lint report ({dt.date.today().isoformat()})")
    print(f"  total issues: {r['count']}")
    for t, c in r["by_type"].items():
        print(f"    {t:25s} {c}")
    if r["issues"]:
        print("\n--- details ---")
        for i in r["issues"]:
            print(f"  [{i['type']}] {i}")


if __name__ == "__main__":
    main()
