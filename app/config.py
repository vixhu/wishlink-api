from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    access_secret: str
    refresh_secret: str = ""
    temp_secret: str = ""
    algorithm: str
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14
    reset_token_expire_minutes: int = 30
    email_verify_expire_minutes: int = 1440
    docs_enabled: bool = True
    cors_origins: str = ""
    webhook_secret: str = ""
    payment_dev_mode: bool = True
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    media_public_base_url: str = "http://localhost:8000/uploads"
    s3_bucket: str = ""
    s3_region: str = ""
    s3_endpoint_url: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
