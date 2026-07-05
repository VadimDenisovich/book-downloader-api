# books

CLI для конвертации книг между форматами и поиска по открытым библиотекам.

Поддерживаемые форматы (любой → любой): `doc, docx, pdf, epub, fb2, md, rtf, djvu, html, txt`.
Движок строит маршрут по графу конвертаций (Дейкстра по «цене качества») и выполняет
шаги внешними инструментами во временной директории.

## Установка

```bash
# зависимости Python
uv sync

# внешние конвертеры (macOS)
brew install pandoc tesseract tesseract-lang djvulibre ocrmypdf libmagic
brew install --cask calibre libreoffice
# pdf2djvu в Homebrew отсутствует (нужен только для направления *→djvu);
# доступен через MacPorts или внутри Docker-образа проекта

# проверить, что нашлось
uv run books doctor
```

## Быстрый старт

```bash
# конвертация файла (по умолчанию в epub, в ~/Books)
uv run books convert book.pdf --to epub
uv run books convert scan.djvu --to epub --ocr        # сканы: OCR-слой через OCRmyPDF
uv run books convert book.doc --to fb2 -o ~/Documents/books

# поиск по библиотекам (Gutenberg + Archive.org) и скачивание
uv run books get "Pride and Prejudice"                # интерактивный выбор номера
uv run books download 1 --convert-to pdf --output-dir ~/Documents/books

# сервисные команды
uv run books formats     # матрица доступных конвертаций (число = шагов маршрута)
uv run books history     # журнал задач (SQLite)
```

## Очередь (опционально)

По умолчанию конвертация синхронная. Для фоновой обработки:

```bash
docker compose up -d rabbitmq
uv run celery -A books.queue.celery_app worker --loglevel=info &
uv run books convert big.pdf --to epub --queue
```

Полностью контейнерный worker (со всеми конвертерами внутри): `docker compose up -d worker`.

## HTTP API (опционально)

```bash
uv run uvicorn books.api.main:create_app --factory
# GET /search?q=tolstoy, POST /convert (через очередь), Swagger на /docs
```

или `docker compose --profile api up -d`.

## Источники книг

| Модуль | Статус |
|---|---|
| `sources/gutenberg.py` | рабочий (Gutendex API) |
| `sources/archive_org.py` | рабочий (advancedsearch + metadata) |
| `sources/generic_api.py` | шаблон: REST-библиотека с ключом |
| `sources/telegram_bots.py` | шаблон: пул телеграм-ботов, ротация суточных лимитов (логика квот рабочая) |

Новый источник: файл в `src/books/sources/` с реализацией `BaseSource.search/download`
и регистрация в `sources/registry.py`. Выдача ранжируется: дата загрузки → формат
(epub > pdf > fb2 > txt) → размер.

## Разработка

```bash
uv run pytest                    # юнит-тесты (без внешних программ)
uv run pytest -m external        # интеграционные, требуют конвертеры
uv run alembic upgrade head      # миграции схемы БД
```

Структура: `convert/` — граф, движок, адаптеры инструментов; `sources/` — плагины
библиотек; `cli/` — Typer-команды; `queue/` — Celery; `api/` — FastAPI;
`core/` — модели SQLAlchemy и enum'ы. Новый конвертер = один адаптер в
`convert/adapters/` + строчка в `ALL_ADAPTERS`.

Данные: `~/Library/Application Support/books` (macOS) — SQLite, кэш скачиваний,
временные директории. Настройки — через `BOOKS_*` env или `.env` (см. `.env.example`).
