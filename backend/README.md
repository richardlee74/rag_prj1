# Fab Process Comparator - Backend

반도체 공정 비교 시스템의 백엔드 서버입니다.

## 주요 기능
- **Docling Integration**: PDF, Word, PPT 등 다양한 문서에서 구조화된 데이터 추출.
- **Ollama (Qwen3VL)**: 비전 모델을 활용한 순서도 분석 및 공정 요약 생성.
- **Semantic Comparison**: 공장 간 공정 차이점 자동 분석.

## 설치 및 실행
1. 의존성 설치 (Poetry):
   ```bash
   poetry install
   ```
2. 서버 실행:
   ```bash
   python -m app.main
   ```

## API 엔드포인트
- `POST /upload`: 문서 업로드 및 Docling 전처리.
- `POST /analyze`: Qwen3VL 기반 상세 분석.
- `POST /compare`: 공정 간 비교 수행.
