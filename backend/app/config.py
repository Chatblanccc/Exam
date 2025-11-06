"""应用配置模块。"""

from functools import lru_cache
from typing import List

from pydantic import AnyUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """集中管理应用配置。"""

    app_name: str = "Primary School Exam Analytics"
    api_prefix: str = "/api"
    backend_cors_origins: List[AnyUrl] | str = []
    database_url: str = "sqlite:///./exam_analytics.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="APP_",
        case_sensitive=False,
    )

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def assemble_cors_origins(cls, value: List[AnyUrl] | str) -> List[str]:
        """将环境变量提供的CORS列表转换成字符串数组。"""

        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        if isinstance(value, list):
            return [str(origin) for origin in value]
        raise ValueError("backend_cors_origins 必须是字符串或字符串列表")


@lru_cache
def get_settings() -> Settings:
    """缓存配置实例以避免重复解析环境变量。"""

    return Settings()

