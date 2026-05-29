from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "kwork-auto"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/kwork_auto"
    db_echo: bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
