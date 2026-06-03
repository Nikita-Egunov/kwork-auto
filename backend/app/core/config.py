from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "kwork-auto-api"
    app_version: str = "1.0.0"
    debug: bool = True

    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "kwork"
    db_password: str = "kwork_pass"
    db_name: str = "kwork_db"

    secret_key: str = "change-me-to-a-random-string"
    playwright_browsers_path: str = "/ms-playwright"
    kwork_url: str = "https://kwork.ru"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    model_config = {"env_prefix": "APP_", "env_file": ".env", "extra": "ignore"}


settings = Settings()
