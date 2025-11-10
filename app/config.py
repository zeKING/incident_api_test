from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DEBUG: bool
    DB_HOST: str
    DB_PORT: str
    DB_USER: str
    DB_PASS: str
    DB_NAME: str
    KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    SUPERUSER_EMAIL: str
    SUPERUSER_PASSWORD: str

    class Config:
        env_file = ".env"


settings: Settings = Settings()
