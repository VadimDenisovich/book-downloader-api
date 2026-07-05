FROM python:3.13-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    calibre pandoc libreoffice-writer \
    ocrmypdf tesseract-ocr tesseract-ocr-rus tesseract-ocr-eng \
    djvulibre-bin pdf2djvu libmagic1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN uv sync --frozen --no-dev

ENV BOOKS_DATA_DIR=/data
VOLUME /data
ENTRYPOINT ["uv", "run"]
CMD ["celery", "-A", "books.queue.celery_app", "worker", "--loglevel=info"]
