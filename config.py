# -*- coding: utf-8 -*-
"""
config — настройки Proxi API и путей проекта.
Переменные из .env (как в папке assistant).
"""
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

# Загрузка .env: сначала из текущей папки, затем из assistant
BASE_DIR = Path(__file__).resolve().parent
_env_local = BASE_DIR / ".env"
_env_assistant = BASE_DIR.parent / "assistant" / ".env"
if _env_local.exists():
    load_dotenv(_env_local)
elif _env_assistant.exists():
    load_dotenv(_env_assistant)
else:
    load_dotenv()

# --- Proxi API (OpenAI-совместимый) ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.proxyapi.ru/openai/v1").strip()
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini").strip()
MAX_COMPLETION_TOKENS = int(os.getenv("MAX_COMPLETION_TOKENS", "2000"))

# --- Генерация изображений (Proxi API, как в assistant) ---
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gpt-image-1-mini").strip()
IMAGE_QUALITY = os.getenv("IMAGE_QUALITY", "medium").strip()

# --- Пути ---
TEMPLATES_DIR = BASE_DIR / "templates"
REPORTS_DIR = BASE_DIR / "reports"
REPORT_TEMPLATE_NAME = "report_template.html"
REPORT_TEMPLATE_WITH_IMAGE_NAME = "report_template_with_image.html"

# --- Логирование ---
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").strip().upper()
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def setup_logging(level: str | None = None) -> None:
    """Настраивает корневой логгер (формат, уровень). Вызвать при старте main.py или app.py."""
    lvl = (level or LOG_LEVEL).upper()
    logging.basicConfig(
        level=getattr(logging, lvl, logging.INFO),
        format=LOG_FORMAT,
        handlers=[logging.StreamHandler()],
        force=True,
    )


if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY не задан. Добавьте в .env (см. env_template.txt).")

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
