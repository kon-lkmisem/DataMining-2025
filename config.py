"""
WebVoyager Agent Configuration
환경변수 기반 설정 관리
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Ollama 설정 - 로컬 기본값, 원격 서버 주소로 변경 가능
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3-vl:30b-a3b-instruct")

# 브라우저 설정
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
WINDOW_WIDTH = int(os.getenv("WINDOW_WIDTH", "1024"))
WINDOW_HEIGHT = int(os.getenv("WINDOW_HEIGHT", "768"))

# 에이전트 설정
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "15"))
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./output")
