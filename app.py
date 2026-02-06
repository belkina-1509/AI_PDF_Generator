# -*- coding: utf-8 -*-
"""
Опциональный Flask API: POST /generate с телом {"transcription": "..."} или multipart file.
Возвращает JSON с путём к PDF или отдаёт файл.
"""
import logging
from pathlib import Path

from flask import Flask, request, jsonify, send_file

# Корень проекта в path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import setup_logging
from utils.ai_processor import process_dialog_with_ai
from utils.pdf_generator import generate_report_pdf

setup_logging()
logger = logging.getLogger(__name__)
app = Flask(__name__)


@app.route("/generate", methods=["POST"])
def generate_report():
    """
    Принимает транскрибацию в JSON: {"transcription": "текст"} или файл (form key "file").
    Возвращает JSON: {"success": true, "path": "reports/report_....pdf"} или отправляет PDF.
    """
    transcription = None
    data = {}
    if request.is_json:
        data = request.get_json() or {}
        transcription = data.get("transcription", "").strip()
    if not transcription and "file" in request.files:
        f = request.files["file"]
        if f.filename:
            transcription = f.read().decode("utf-8", errors="replace").strip()

    if not transcription:
        logger.warning("POST /generate: транскрибация не передана")
        return jsonify({"success": False, "error": "Не передана транскрибация (JSON transcription или file)"}), 400

    with_image = data.get("with_image", request.form.get("with_image", "false"))
    with_image = str(with_image).lower() in ("true", "1", "yes")

    logger.info("POST /generate: запрос на отчёт, длина=%s, with_image=%s", len(transcription), with_image)
    try:
        report_data = process_dialog_with_ai(transcription)
        pdf_path = generate_report_pdf(
            report_data,
            with_image=with_image,
            transcription=transcription if with_image else "",
        )
        rel = pdf_path.relative_to(Path(__file__).resolve().parent)
        logger.info("POST /generate: отчёт создан %s", rel)
        return jsonify({"success": True, "path": str(rel)})
    except Exception as e:
        logger.exception("POST /generate: ошибка %s", e)
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/generate/download", methods=["POST"])
def generate_report_download():
    """Как /generate, но в ответ отдаётся сам PDF-файл."""
    transcription = None
    data = {}
    if request.is_json:
        data = request.get_json() or {}
        transcription = data.get("transcription", "").strip()
    if not transcription and "file" in request.files:
        f = request.files["file"]
        if f.filename:
            transcription = f.read().decode("utf-8", errors="replace").strip()

    if not transcription:
        logger.warning("POST /generate/download: транскрибация не передана")
        return jsonify({"error": "Не передана транскрибация"}), 400

    with_image = data.get("with_image", request.form.get("with_image", "false"))
    with_image = str(with_image).lower() in ("true", "1", "yes")

    logger.info("POST /generate/download: запрос, длина=%s, with_image=%s", len(transcription), with_image)
    try:
        report_data = process_dialog_with_ai(transcription)
        pdf_path = generate_report_pdf(
            report_data,
            with_image=with_image,
            transcription=transcription if with_image else "",
        )
        logger.info("POST /generate/download: отдача файла %s", pdf_path.name)
        return send_file(pdf_path, as_attachment=True, download_name=pdf_path.name)
    except Exception as e:
        logger.exception("POST /generate/download: ошибка %s", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
