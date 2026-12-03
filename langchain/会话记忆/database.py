"""数据库配置（按飞书 Day06 文档的结构，从环境变量 / .env 读取）

默认连接本机 PostgreSQL 的 my_practice 库，所有会话记忆都保存在这里，
不需要另建 insurance 库。

密码等敏感信息只放在同目录的 .env（已被 .gitignore 忽略），不要写死在代码里。
"""

from pathlib import Path

from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

# .env 固定放在本文件所在目录，避免受“工作目录”影响
ENV_FILE = Path(__file__).resolve().parent / ".env"


class EnvSettings(BaseSettings):
    """所有配置类的基类：支持 .env 和同名环境变量覆盖默认值"""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


class DatabaseSettings(EnvSettings):
    """数据库相关设置"""

    host: str = Field(alias="DB_HOST", default="localhost")
    port: int = Field(alias="DB_PORT", default=5432)
    name: str = Field(alias="DB_NAME", default="my_practice")
    user: str = Field(alias="DB_USER", default="postgres")
    password: str = Field(alias="DB_PASSWORD")  # 必填，从 .env / 环境变量读取，禁止写死
    echo: bool = Field(alias="DB_ECHO", default=False)
    pool_size: int = Field(alias="DB_POOL_SIZE", default=5)
    max_overflow: int = Field(alias="DB_MAX_OVERFLOW", default=10)
    pool_timeout: int = Field(alias="DB_POOL_TIMEOUT", default=30)
    pool_recycle: int = Field(alias="DB_POOL_RECYCLE", default=1800)

    def build_url(self, scheme: str) -> str:
        return PostgresDsn.build(
            scheme=scheme,
            host=self.host,
            port=self.port,
            username=self.user,
            password=self.password,
            path=self.name,
        ).encoded_string()

    @computed_field
    @property
    def url(self) -> str:
        """SQLAlchemy 用（异步驱动 asyncpg），当前控制台版暂时用不到"""
        return self.build_url("postgresql+asyncpg")

    @computed_field
    @property
    def checkpoint_url(self) -> str:
        """LangGraph Checkpointer 用（psycopg 驱动）"""
        return self.build_url("postgresql")


class Settings(EnvSettings):
    """全局配置，用法：settings.db.checkpoint_url"""

    db: DatabaseSettings = Field(default_factory=DatabaseSettings)


settings = Settings()