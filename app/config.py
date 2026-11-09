from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    access_secret: str
    algorithm: str
    access_token_expire_minutes: int
    docs_enabled: bool = True
    webhook_secret: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
