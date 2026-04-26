"""
설정 모듈 — 모든 설정값을 한 곳에서 관리 (교수님 rag_lab 스타일)

harness engineering 관점:
    - 설정을 중앙화해 변경 시 영향 범위를 명확히
    - 환경변수로 외부에서 override 가능
    - config import만 하면 어디서든 동일한 값 참조
"""
import os
from pathlib import Path

# python-dotenv는 선택적 — Colab 환경에서는 보통 userdata로 로드하므로
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── 경로 설정 ───────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).parent.parent
RAW_DIR = PROJECT_ROOT / "raw"           # 원본 논문 요약 (김소연 구조)
WIKI_DIR = PROJECT_ROOT / "wiki"         # LLM compile된 지식 페이지
SCHEMA_DIR = PROJECT_ROOT / "schema"     # PageSpec 계약
CACHE_DIR = PROJECT_ROOT / ".cache"      # embedding 등 캐시

for d in [RAW_DIR, WIKI_DIR, SCHEMA_DIR, CACHE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# 교수님 원본의 PAPERS_DIR과 호환 (별칭)
PAPERS_DIR = RAW_DIR

# ── LLM 설정 ────────────────────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-opus-4-7")

# provider 선택: 'anthropic' | 'openai' | 자동 | 'mock'
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "").strip().lower()

# ── 임베딩 설정 ──────────────────────────────────────────────────────
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384      # MiniLM-L6-v2 output dimension

# ── 청킹 설정 ────────────────────────────────────────────────────────
CHUNK_SIZE = 2000        # 문자 수 기준 (≈ 500 토큰)
CHUNK_OVERLAP = 200      # 겹치는 문자 수

# ── 검색 설정 ────────────────────────────────────────────────────────
TOP_K = 5                # 검색 시 반환할 청크 수
