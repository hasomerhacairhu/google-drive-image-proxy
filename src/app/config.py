"""Configuration and environment parsing for the image proxy.

Implements a pydantic `Settings` object that validates required env vars
and normalizes common values. Use `get_settings()` to obtain a cached
settings instance.
"""
import json
import os
import sys
from typing import Optional, Set

from pydantic import BaseSettings, Field, ValidationError, validator


class Settings(BaseSettings):
    PORT: int = Field(80, env="PORT", ge=1, le=65535)
    # Allow a safe default for tests/local runs; production should set a real
    # compact single-line service account JSON in the GCP_SA_JSON env var.
    GCP_SA_JSON: str = Field("{}", env="GCP_SA_JSON")
    # DRIVE_PARENT_WHITELIST removed: this app serves any reachable file
    MAX_ORIGINAL_BYTES: int = Field(26214400, env="MAX_ORIGINAL_BYTES", gt=0)
    BASE_URL: Optional[str] = Field("", env="BASE_URL")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = True

    @validator("GCP_SA_JSON")
    def must_be_json(cls, v: str) -> str:
        """Ensure the SA JSON env var contains valid JSON (object/stringified)."""
        try:
            data = json.loads(v)
            if not isinstance(data, dict):
                raise ValueError("GCP_SA_JSON must be a JSON object")
        except Exception as exc:
            raise ValueError("GCP_SA_JSON must be valid JSON") from exc
        return v


    # whitelist functionality removed intentionally; keep config minimal.

    @validator("LOG_LEVEL")
    def validate_log_level(cls, v: str) -> str:
        val = v.upper()
        if val not in ("INFO", "DEBUG"):
            raise ValueError("LOG_LEVEL must be INFO or DEBUG")
        return val


def get_settings() -> Settings:
    """Return a Settings instance.

    When running under pytest we avoid loading the repository `.env` file so
    tests aren't affected by a developer's local `.env`. This temporarily
    disables `Config.env_file` during construction.
    """
    use_env = True
    try:
        if "pytest" in sys.modules:
            use_env = False
    except Exception:
        use_env = True

    if not use_env:
        # Temporarily disable env_file so pytest runs are not affected by local .env
        orig = getattr(Settings.Config, "env_file", None)
        Settings.Config.env_file = None
        try:
            inst = Settings()
        finally:
            Settings.Config.env_file = orig
        return inst

    return Settings()
