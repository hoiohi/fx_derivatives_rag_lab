# FX Derivatives RAG Lab — Wiki Index

> 본 wiki는 `src/ingest.py` 실행 후 자동으로 생성/갱신됩니다.
> 이 index는 사람이 탐색을 시작하는 진입점이자, query agent가 shallow
> routing에 참조하는 목차입니다.

## 📁 Structure
- [concepts/](concepts/)   — 헷지이론, 방법론, 가설 등 개념 페이지
- [papers/](papers/)       — 개별 논문 페이지 (옵션)
- [entities/](entities/)   — 저자·데이터소스 엔티티

## 🏗️ How this differs from RAG
이 wiki는 **구조화된 지식 네트워크**이지, 검색 대상 chunk 더미가 아닙니다.
매 쿼리마다 raw를 다시 검색하지 않고, 이미 compile된 개념 page를 읽습니다.

## ⚙️ Ops
```bash
# Ingest one source
python -m src.ingest --source smith_stulz_1985

# Ingest all
python -m src.ingest

# Ask a question
python -m src.query "왜 Tobit 모형을 쓰는가?" --save

# Lint
python -m src.lint
```
