# WebVoyager Agent with LangGraph

WebVoyager 논문 기반의 멀티모달 웹 에이전트입니다. LangGraph를 사용하여 구현되었으며, Ollama Qwen3 VL 비전 모델을 통해 웹 페이지를 분석하고 태스크를 수행합니다.

## 특징

- **멀티모달 분석**: 스크린샷과 요소 정보를 함께 분석
- **LangGraph 워크플로우**: 상태 기반 에이전트 그래프
- **Ollama 통합**: 로컬/원격 Ollama 서버 지원
- **Playwright 브라우저**: 안정적인 브라우저 자동화

## 설치

### 1. 환경 설정

```bash
conda activate langGraph
pip install -r requirements.txt
playwright install chromium
```

### 2. Ollama 모델 다운로드

```bash
ollama pull qwen3-vl:30b-a3b-instruct
```

### 3. 환경변수 설정 (선택)

```bash
cp .env.example .env
# .env 파일 수정
```

## 사용법

```bash
# 기본 실행
python run.py --task "Google에서 'Python' 검색하기" --url "https://www.google.com"

# 최대 반복 횟수 지정
python run.py -t "Wikipedia에서 AI 검색" -u "https://www.wikipedia.org" -m 10
```

## 설정

`.env` 파일에서 설정 가능:

| 변수 | 설명 | 기본값 |
|------|------|--------|
| `OLLAMA_BASE_URL` | Ollama 서버 주소 | `http://localhost:11434` |
| `OLLAMA_MODEL` | 사용할 비전 모델 | `qwen3-vl:30b-a3b-instruct` |
| `HEADLESS` | 헤드리스 모드 | `false` |
| `MAX_ITERATIONS` | 최대 반복 횟수 | `15` |

## 프로젝트 구조

```
WebVoyager/
├── run.py              # 메인 실행 스크립트
├── config.py           # 설정 관리
├── src/
│   ├── graph/          # LangGraph 관련
│   │   ├── state.py    # AgentState 정의
│   │   ├── nodes.py    # 노드 함수들
│   │   └── builder.py  # 그래프 빌더
│   ├── browser/        # 브라우저 제어
│   │   ├── controller.py
│   │   └── annotator.py
│   ├── llm/            # LLM 통합
│   │   ├── vision.py
│   │   └── prompts.py
│   └── actions/        # 액션 실행
│       └── executor.py
└── data/               # 샘플 데이터
```

## 참고

- [WebVoyager 논문](https://arxiv.org/abs/2401.13919)
- [LangGraph 문서](https://langchain-ai.github.io/langgraph/)
