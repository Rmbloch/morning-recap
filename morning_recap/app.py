from fastapi import FastAPI

from .api import router


def create_app() -> FastAPI:
    app = FastAPI(title="Morning Recap (simple)", version="3.2.0")
    app.include_router(router)
    return app


app = create_app()


