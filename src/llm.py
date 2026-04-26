"""
LLM 호출 모듈 — 교수님 rag_lab의 llm.py 스타일.

인터페이스:
    llm_call(prompt, system=None, ...) -> str
    llm_call_json(prompt, system=None, ...) -> dict

provider: Anthropic / OpenAI / mock 자동 선택.
"""
from __future__ import annotations
import json
import os

from . import config


def _active_provider() -> str:
    """Provider 선택. LLM_PROVIDER env로 명시, 미지정 시 키 존재로 자동 선택."""
    explicit = config.LLM_PROVIDER
    if explicit in ("anthropic", "openai", "mock"):
        return explicit
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    return "mock"


def llm_call(
    prompt: str,
    system: str | None = None,
    max_tokens: int = 2000,
    temperature: float = 0.3,
) -> str:
    """
    단일 텍스트 응답을 반환하는 공통 LLM 호출 함수.
    교수님 rag_lab.llm.llm_call과 동일한 시그니처.
    """
    system = system or "You are a helpful assistant."
    provider = _active_provider()

    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text

    if provider == "openai":
        from openai import OpenAI
        client = OpenAI()
        resp = client.chat.completions.create(
            model=config.LLM_MODEL,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        return resp.choices[0].message.content or ""

    # mock
    return _mock_response(system, prompt)


def llm_call_json(
    prompt: str,
    system: str | None = None,
    max_tokens: int = 2000,
) -> dict:
    """JSON 응답을 받아 dict로 파싱해 반환."""
    sys_with_json = (
        (system or "You are a helpful assistant.")
        + "\n\nRespond ONLY with a valid JSON object, no markdown fences."
    )
    raw = llm_call(prompt, system=sys_with_json, max_tokens=max_tokens, temperature=0.1)
    # 방어적 파싱: ```json 펜스 제거
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").replace("json\n", "", 1).strip("`\n ")
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from LLM: {e}\nraw: {raw[:500]}")


# ---------- Mock mode (API 키 없는 환경에서 구조 시연) ----------
def _mock_response(system: str, prompt: str) -> str:
    sys_lower = system.lower() if system else ""
    if "routing" in sys_lower:
        return json.dumps({
            "relevant_pages": [
                "hedging-theory",
                "underinvestment-hypothesis",
                "probit-tobit-methodology",
                "literature-gap",
            ],
            "new_pages_suggested": [],
        }, ensure_ascii=False)
    if "synthesis" in sys_lower:
        return "## Mock Synthesis\n\n(로컬 모드: API 키 없음. 실제 synthesis 생략.)\n"
    if "query" in sys_lower or "answer" in sys_lower:
        return ("(로컬 mock) 질문 관련 wiki page를 참조해 답변합니다. "
                "API 키 설정 시 실제 답변 생성됩니다.")
    if "research assistant" in sys_lower or "passages" in sys_lower:
        return ("(로컬 mock) 검색된 청크를 바탕으로 답변합니다. "
                "API 키 설정 시 실제 답변이 생성됩니다.")
    return "(mock response)"
