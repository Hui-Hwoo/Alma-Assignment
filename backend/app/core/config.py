from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SUPABASE_URL: str
    SUPABASE_SERVICE_ROLE_KEY: str

    RESEND_API_KEY: str
    ATTORNEY_NOTIFICATION_EMAIL: str = ""

    FRONTEND_URL: str
    CORS_ORIGINS: str = ""

    RESUME_MAX_SIZE_BYTES: int = 5 * 1024 * 1024
    RESUME_ALLOWED_EXTENSIONS: set[str] = {".pdf", ".docx"}
    RESUME_ALLOWED_CONTENT_TYPES: set[str] = {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }
    RESUME_URL_EXPIRY_SECONDS: int = 120
    RATE_LIMIT_ENABLED: bool = True

    @property
    def jwks_url(self) -> str:
        return f"{self.SUPABASE_URL}/auth/v1/.well-known/jwks.json"

    @property
    def cors_origins_list(self) -> list[str]:
        if not self.CORS_ORIGINS:
            return []
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
