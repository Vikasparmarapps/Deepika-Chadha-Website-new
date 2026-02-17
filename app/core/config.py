"""
Configuration management for EPS Proxy Service
"""
from pydantic_settings import BaseSettings
from pydantic import BaseModel, model_validator
from typing import List, Dict, Optional


class OriginCredentials(BaseModel):
    """Credentials tied to a specific CORS origin"""
    TOKEN: str
    USER_ID: str
    PASSWORD: str


class Settings(BaseSettings):
    """
    All values are loaded from environment variables / .env file by
    pydantic-settings BEFORE any code in this class runs.
    Never call os.getenv() here — just declare the field and pydantic
    will populate it automatically.
    """

    # ----------------------------------------------------------------
    # Shared / fallback credentials (used when origin has no override)
    # ----------------------------------------------------------------
    TOKEN: str = ""
    USER_ID: str = ""
    PASSWORD: str = ""

    # ----------------------------------------------------------------
    # Per-site credential overrides
    # Only set these in .env if a site needs different credentials.
    # If left empty they fall back to TOKEN / USER_ID / PASSWORD above.
    # ----------------------------------------------------------------
    DCO_TOKEN: str = ""
    DCO_USER_ID: str = ""
    DCO_PASSWORD: str = ""

    # ----------------------------------------------------------------
    # API config
    # ----------------------------------------------------------------
    EPS_BASE_URL: str = "http://api.epspl.co.in/api/Client/TrackingDetail"
    REQUEST_TIMEOUT: int = 20
    LOG_LEVEL: str = "INFO"

    # ----------------------------------------------------------------
    # Built after all env vars are loaded — do NOT set this in .env
    # ----------------------------------------------------------------
    ORIGIN_CREDENTIALS: Dict[str, OriginCredentials] = {}

    class Config:
        env_file = ".env"
        case_sensitive = True

    # ----------------------------------------------------------------
    # Build the credentials map once, after pydantic has loaded .env
    # ----------------------------------------------------------------
    @model_validator(mode="after")
    def build_origin_credentials(self) -> "Settings":
        """
        Runs after pydantic has resolved every field from .env.
        Safe to reference self.TOKEN, self.DCO_USER_ID, etc. here.
        """
        self.ORIGIN_CREDENTIALS = {
            "https://deepikachadha.com": OriginCredentials(
                TOKEN    = self.DCO_TOKEN,
                USER_ID  = self.DCO_USER_ID,
                PASSWORD = self.DCO_PASSWORD,
            ),
            "https://kapdadori.com": OriginCredentials(
                TOKEN    = self.TOKEN,
                USER_ID  = self.USER_ID,
                PASSWORD = self.PASSWORD,
            ),
            "https://www.deepikachadhaofficial.com": OriginCredentials(
                TOKEN    = self.DCO_TOKEN,
                USER_ID  = self.DCO_USER_ID,
                PASSWORD = self.DCO_PASSWORD,
            ),
        }
        return self

    # ----------------------------------------------------------------
    # Helpers
    # ----------------------------------------------------------------
    @property
    def cors_origins(self) -> List[str]:
        """Single source of truth for allowed CORS origins."""
        return list(self.ORIGIN_CREDENTIALS.keys())
    
    

    def get_credentials_for_origin(self, origin: Optional[str]) -> OriginCredentials:
        """
        Return credentials for the given Origin header value.
        Falls back to global creds for unknown / missing origins
        (e.g. direct Postman calls, server-to-server).
        """
        if origin and origin in self.ORIGIN_CREDENTIALS:
            return self.ORIGIN_CREDENTIALS[origin]

        return OriginCredentials(
            TOKEN    = self.TOKEN,
            USER_ID  = self.USER_ID,
            PASSWORD = self.PASSWORD,
        )

    def validate_env_vars(self) -> List[str]:
        """Return names of required env vars that are missing."""
        return [k for k in ("TOKEN", "USER_ID", "PASSWORD") if not getattr(self, k)]
    

settings = Settings()