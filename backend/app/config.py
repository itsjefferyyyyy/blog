from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./blog.db"
    author_email: str = ""
    author_password: str = ""
    session_days: int = 14


settings = Settings()
