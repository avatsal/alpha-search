from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./alpha_search.db"
    environment: str = "development"
    require_auth: bool = False
    # Comma-separated allowed emails e.g. "a@x.com,b@x.com"
    allowed_emails: str = ""
    # Allowed domain e.g. "capillarytech.com" — checked if allowed_emails is empty
    allowed_email_domain: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}

    def is_email_allowed(self, email: str) -> bool:
        if self.allowed_emails:
            allowed = {e.strip().lower() for e in self.allowed_emails.split(",") if e.strip()}
            return email.lower() in allowed
        if self.allowed_email_domain:
            return email.lower().endswith(f"@{self.allowed_email_domain.lower()}")
        return True  # no restriction configured

    @property
    def db_url(self) -> str:
        # Render provides postgres:// but SQLAlchemy 1.4+ requires postgresql://
        url = self.database_url
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        return url


settings = Settings()
