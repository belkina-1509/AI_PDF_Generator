# -*- coding: utf-8 -*-
"""
AI Client Report Generator — основной файл.
Читает транскрибацию (файл или ввод), отправляет в ИИ, генерирует PDF-отчёт.
Варианты: без картинки (по умолчанию) или с изображением воронки продаж (--with-image).
"""
import argparse
import logging
import sys
from pathlib import Path

# Корень проекта в sys.path для импорта config
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import setup_logging
from utils.ai_processor import process_dialog_with_ai
from utils.pdf_generator import generate_report_pdf

logger = logging.getLogger(__name__)


def read_transcription(source: str | None = None) -> str:
    """
    Читает транскрибацию: из файла (если передан путь) или из stdin.
    """
    if source and Path(source).is_file():
        text = Path(source).read_text(encoding="utf-8").strip()
        logger.info("Транскрибация загружена из файла: %s (%s символов)", source, len(text))
        return text
    if source:
        logger.info("Транскрибация передана строкой (%s символов)", len(source.strip()))
        return source.strip()
    logger.debug("Ожидание ввода транскрибации с клавиатуры")
    print("Введите транскрибацию (завершите пустой строкой или Ctrl+Z Enter):")
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    return "\n".join(lines).strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI Client Report Generator — формирование PDF-отчётов по диалогам с клиентами"
    )
    parser.add_argument(
        "source",
        nargs="?",
        default=None,
        help="Путь к файлу транскрибации (.txt) или текст диалога",
    )
    parser.add_argument(
        "--with-image",
        action="store_true",
        help="Генерировать отчёт с изображением воронки продаж (LLM + gpt-image-1-mini)",
    )
    args = parser.parse_args()

    setup_logging()
    logger.info("Запуск AI Client Report Generator (with_image=%s)", args.with_image)

    source = args.source
    if source is None and sys.stdin.isatty():
        print("Использование: python main.py [--with-image] <путь_к_файлу.txt>")
        print("  --with-image  — отчёт с визуализацией воронки продаж")
        source = input("Путь к файлу транскрибации (или Enter для ввода с клавиатуры): ").strip() or None

    transcription = read_transcription(source)
    if not transcription:
        logger.error("Транскрибация пуста")
        print("Ошибка: транскрибация пуста.")
        sys.exit(1)

    logger.info("Анализ диалога с помощью ИИ (длина текста: %s символов)", len(transcription))
    report_data = process_dialog_with_ai(transcription)
    logger.info("ИИ вернул данные: client=%s, lead_status=%s", report_data.get("client_name"), report_data.get("lead_status"))

    logger.info("Формирование PDF (вариант: %s)", "с картинкой" if args.with_image else "без картинки")
    pdf_path = generate_report_pdf(
        report_data,
        with_image=args.with_image,
        transcription=transcription if args.with_image else "",
    )

    try:
        rel_path = pdf_path.relative_to(Path(__file__).resolve().parent)
    except ValueError:
        rel_path = pdf_path
    logger.info("Отчёт успешно создан: %s", rel_path)
    print(f"Отчёт успешно создан: {rel_path}")


if __name__ == "__main__":
    main()
