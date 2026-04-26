"""
Evaluator — 여러 RAG 시스템의 응답을 표준 메트릭으로 비교

교수님 rag_lab.evaluate.Evaluator와 동일한 역할:
    여러 RAG 시스템에 같은 질문을 던져 응답을 표화·비교한다.

본 구현이 측정하는 항목:
    - 응답 시간 (retrieval / generation / total)
    - 답변 길이 (chars, words)
    - 사용된 source 개수 및 다양성
    - context 길이 (어떤 시스템이 LLM에 더 많은 정보를 넘기나)
    - 시스템간 답변 overlap (공통 어휘 비율)

본 평가 프레임워크는 정답 정확도를 측정하지 않는다. RAG 시스템의 본질은
"어떤 정보를 어떻게 조립했는가"이므로, 정량적 정답률보다 retrieval 패턴과
응답 특성을 비교하는 것이 더 의미 있다 (Lewis et al. 2020 RAG paper 관점).
"""
from __future__ import annotations
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class EvalRow:
    """단일 (질문, 시스템) 쌍의 평가 결과."""
    question: str
    system: str
    answer: str
    retrieval_time: float
    generation_time: float
    total_time: float
    n_sources: int
    sources: list[str]
    answer_chars: int
    answer_words: int
    context_length: int = 0


@dataclass
class EvalReport:
    """전체 평가 리포트."""
    rows: list[EvalRow] = field(default_factory=list)

    def to_table(self) -> str:
        """텍스트 표 형식으로 포맷팅."""
        if not self.rows:
            return "(no eval rows)"
        lines = []
        sep = "─" * 100
        lines.append(sep)
        lines.append(
            f"{'Question':35s} | {'System':18s} | "
            f"{'Time(s)':>8s} | {'Chars':>6s} | {'Sources':>8s}"
        )
        lines.append(sep)
        prev_q = None
        for r in self.rows:
            qshort = r.question[:33] + "…" if len(r.question) > 34 else r.question
            qcell = "" if r.question == prev_q else qshort
            lines.append(
                f"{qcell:35s} | {r.system:18s} | "
                f"{r.total_time:>8.2f} | {r.answer_chars:>6d} | {r.n_sources:>8d}"
            )
            prev_q = r.question
        lines.append(sep)
        return "\n".join(lines)


class Evaluator:
    """
    RAG 시스템 비교 평가기.

    사용법:
        >>> evaluator = Evaluator()
        >>> evaluator.add_system("Standard RAG", lambda q: rag_std.query(q))
        >>> evaluator.add_system("wiki-LLM", lambda q: wiki_query(q))
        >>> report = evaluator.run([
        ...     "왜 Tobit인가?",
        ...     "환변동성과 distress cost의 관계는?",
        ... ])
        >>> print(report.to_table())
    """

    def __init__(self):
        self.systems: dict[str, Callable[[str], Any]] = {}

    def add_system(self, name: str, query_fn: Callable[[str], Any]):
        """평가 대상 시스템 추가. query_fn은 question을 받아 응답 객체를 반환."""
        self.systems[name] = query_fn

    def _normalize_response(self, system: str, response: Any, elapsed: float) -> EvalRow:
        """
        다양한 응답 형식(StandardRAG.RAGResult, wiki_query dict 등)을 EvalRow로 통일.
        """
        # StandardRAG.RAGResult (dataclass)
        if hasattr(response, "answer") and hasattr(response, "retrieval_time"):
            answer = response.answer
            return EvalRow(
                question="",   # 호출 측에서 채움
                system=system,
                answer=answer,
                retrieval_time=response.retrieval_time,
                generation_time=response.generation_time,
                total_time=response.total_time,
                sources=list(response.sources),
                n_sources=len(response.sources),
                answer_chars=len(answer),
                answer_words=len(answer.split()),
                context_length=getattr(response, "context_length", 0),
            )
        # rag_baseline.rag_answer (dict with 'answer', 'hits') — 'hits' 키로 먼저 식별
        if isinstance(response, dict) and "hits" in response:
            answer = response.get("answer", "")
            sources = sorted({h.split("::")[0] for h in response["hits"]})
            return EvalRow(
                question="",
                system=system,
                answer=answer,
                retrieval_time=0.0,
                generation_time=0.0,
                total_time=elapsed,
                sources=sources,
                n_sources=len(sources),
                answer_chars=len(answer),
                answer_words=len(answer.split()),
                context_length=0,
            )
        # wiki_query 결과 (dict with 'answer', 'used_pages')
        if isinstance(response, dict) and "answer" in response:
            answer = response["answer"]
            used_pages = response.get("used_pages", [])
            sources = sorted({s for u in used_pages for s in u.get("sources", [])})
            return EvalRow(
                question="",
                system=system,
                answer=answer,
                retrieval_time=0.0,        # wiki_query는 별도 계측 안 함
                generation_time=0.0,
                total_time=elapsed,
                sources=sources,
                n_sources=len(sources),
                answer_chars=len(answer),
                answer_words=len(answer.split()),
                context_length=0,
            )
        # fallback: 문자열 응답
        s = str(response)
        return EvalRow(
            question="", system=system, answer=s,
            retrieval_time=0.0, generation_time=0.0, total_time=elapsed,
            sources=[], n_sources=0,
            answer_chars=len(s), answer_words=len(s.split()),
        )

    def run(self, questions: list[str]) -> EvalReport:
        """모든 (질문, 시스템) 쌍을 실행하고 표화."""
        report = EvalReport()
        for q in questions:
            for sys_name, fn in self.systems.items():
                t0 = time.time()
                try:
                    resp = fn(q)
                    elapsed = time.time() - t0
                    row = self._normalize_response(sys_name, resp, elapsed)
                except Exception as e:
                    elapsed = time.time() - t0
                    row = EvalRow(
                        question="", system=sys_name,
                        answer=f"[ERROR] {type(e).__name__}: {e}",
                        retrieval_time=0.0, generation_time=0.0, total_time=elapsed,
                        sources=[], n_sources=0, answer_chars=0, answer_words=0,
                    )
                row.question = q
                report.rows.append(row)
        return report

    @staticmethod
    def jaccard_overlap(text_a: str, text_b: str) -> float:
        """두 답변의 단어 수준 자카드 유사도 (0=완전 다름, 1=동일)."""
        toks_a = set(re.findall(r"[가-힣A-Za-z]+", text_a.lower()))
        toks_b = set(re.findall(r"[가-힣A-Za-z]+", text_b.lower()))
        if not toks_a and not toks_b:
            return 1.0
        if not toks_a or not toks_b:
            return 0.0
        return len(toks_a & toks_b) / len(toks_a | toks_b)

    @staticmethod
    def source_diversity(rows: list[EvalRow]) -> dict[str, float]:
        """system별 평균 source 개수 — 다양한 source를 통합한 시스템이 우월."""
        agg: dict[str, list[int]] = {}
        for r in rows:
            agg.setdefault(r.system, []).append(r.n_sources)
        return {s: sum(v) / len(v) for s, v in agg.items()}
