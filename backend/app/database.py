"""数据库会话与基础模型配置。"""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import get_settings


settings = get_settings()


class Base(DeclarativeBase):
    """SQLAlchemy声明式基类。"""


engine_kwargs: dict[str, object] = {"pool_pre_ping": True, "future": True}
if settings.database_url.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(settings.database_url, **engine_kwargs)
SessionLocal = sessionmaker(engine, expire_on_commit=False, class_=Session, future=True)


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    """提供一个事务范围的会话上下文管理器。"""

    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:  # pragma: no cover - 统一处理异常即可
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    """FastAPI依赖，按请求提供数据库会话。"""

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

