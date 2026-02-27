from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    COR_API_KEY: str
    COR_CLIENT_SECRET: str
    COR_BASE_URL: str = "https://api.projectcor.com/v1"
    COR_AUTH_URL: str = "https://api.projectcor.com/v1/oauth/token"
    LOG_LEVEL: str = "INFO"
    API_TIMEOUT: int = 30
