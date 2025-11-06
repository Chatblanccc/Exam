"""FastAPI应用入口。"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import Base, engine
from .routers import api_router


settings = get_settings()

app = FastAPI(title=settings.app_name)

if settings.backend_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.backend_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.on_event("startup")
def on_startup() -> None:
    """应用启动时自动创建数据库表。"""

    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """运行状况探针。"""

    return {"status": "ok"}


app.include_router(api_router, prefix=settings.api_prefix)

