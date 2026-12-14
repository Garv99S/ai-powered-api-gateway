from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "AI API Gateway"

    APP_ENV: str = "development"

    DEBUG: bool = True

    JWT_SECRET: str = "local-development-secret"

    JWT_ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    REDIS_URL: str = "redis://localhost:6379/0"

    RATE_LIMIT_REQUESTS: int = 10

    RATE_LIMIT_WINDOW_SECONDS: int = 60

    DOWNSTREAM_BASE_URL: str = "https://httpbin.org"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
