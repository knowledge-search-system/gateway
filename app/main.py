from fastapi import FastAPI

from app.errors import register_exception_handlers
from app.routers import health


def create_app() -> FastAPI:
    app = FastAPI(title="gateway")
    register_exception_handlers(app)
    app.include_router(health.router)
    return app


app = create_app()
