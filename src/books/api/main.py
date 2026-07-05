from fastapi import FastAPI

from books.api.routes import convert, search


def create_app() -> FastAPI:
    app = FastAPI(title="books API", version="0.1.0")
    app.include_router(convert.router, prefix="/convert", tags=["convert"])
    app.include_router(search.router, prefix="/search", tags=["search"])
    return app
