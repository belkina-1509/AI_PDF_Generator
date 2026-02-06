# AI Client Report Generator

Автоматическое формирование PDF-отчётов по диалогам с клиентами с помощью ИИ и HTML-шаблонов.

## Установка

1. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Скопируйте `env_template.txt` в `.env` и укажите `OPENAI_API_KEY` (настройки Proxi API — как в папке assistant).
3. На Windows для WeasyPrint может потребоваться [GTK3 Runtime](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases).

## Запуск

**Из файла с транскрибацией (отчёт без картинки):**
```bash
python main.py example_transcription.txt
```

**Отчёт с изображением воронки продаж** (LLM формирует промпт, gpt-image-1-mini генерирует картинку):
```bash
python main.py --with-image example_transcription.txt
```

**Интерактивно:**
```bash
python main.py
```

**Через Flask API (опционально):**
```bash
python app.py
```
- `POST /generate` — тело `{"transcription": "текст", "with_image": true/false}` или загрузка файла; form-поле `with_image` при загрузке файла.
- `POST /generate/download` — то же, в ответе отдаётся сам PDF.

## Структура

- `main.py` — основной сценарий: чтение транскрибации → ИИ → PDF.
- `templates/report_template.html` — HTML-шаблон отчёта.
- `reports/` — каталог для сгенерированных PDF.
- `utils/ai_processor.py` — вызов OpenAI, извлечение JSON (client_name, topic, main_request, mood, next_steps).
- `utils/pdf_generator.py` — Jinja2 + WeasyPrint, сохранение в `reports/report_YYYY-MM-DD_HH-MM.pdf`.

- **Вариант 1** — отчёт без изображения (по умолчанию).
- **Вариант 2** — отчёт с визуализацией воронки продаж: LLM формирует промпт из транскрибации, gpt-image-1-mini генерирует изображение; картинка вставляется в PDF.

Файл `example_transcription.txt` — пример транскрибации разговора менеджера по продаже недвижимости с клиентом.
