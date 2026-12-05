"""Application configuration and project path definitions."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent
ENV_FILE: Path = PROJECT_ROOT / ".env"

BACKEND_DIR: Path = PROJECT_ROOT / "backend"
KNOWLEDGE_DIR: Path = PROJECT_ROOT / "knowledge"
CORE_KNOWLEDGE_FILE: Path = KNOWLEDGE_DIR / "core" / "bw_knowledge_base.md"
OVERRIDES_FILE: Path = KNOWLEDGE_DIR / "overrides.md"
BRAND_DIR: Path = KNOWLEDGE_DIR / "brand"
BRAND_FILE: Path = BRAND_DIR / "brand.json"
SOP_INDEX_FILE: Path = KNOWLEDGE_DIR / "sop_index.csv"

SOPS_DIR: Path = KNOWLEDGE_DIR / "sops"
SOPS_CUSTOMER_DIR: Path = SOPS_DIR / "customer"
SOPS_BACKGROUND_DIR: Path = SOPS_DIR / "background"
SOPS_INTERNAL_DIR: Path = SOPS_DIR / "internal"

PROMPTS_DIR: Path = BACKEND_DIR / "app" / "prompts"
SYSTEM_PROMPT_FILE: Path = PROMPTS_DIR / "system_prompt.md"

DATA_DIR: Path = PROJECT_ROOT / "data"
DATA_EXTRACTED_DIR: Path = DATA_DIR / "extracted"
DATA_CHUNKS_DIR: Path = DATA_DIR / "chunks"
DATA_VECTORSTORE_DIR: Path = DATA_DIR / "vectorstore"

WIDGET_DIR: Path = PROJECT_ROOT / "widget"


def ensure_not_internal_sop(path: Path) -> Path:
    """Block any access to files inside knowledge/sops/internal/."""
    resolved = path.resolve()
    internal_root = SOPS_INTERNAL_DIR.resolve()
    if resolved == internal_root or internal_root in resolved.parents:
        raise PermissionError(
            "Access to knowledge/sops/internal/ is strictly forbidden."
        )
    return resolved


class Settings(BaseSettings):
    """Runtime settings loaded from the project root .env file."""

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ANTHROPIC_API_KEY: str = Field(default="", repr=False)
    CLAUDE_MODEL: str
    MAX_OUTPUT_TOKENS: int = 600
    SOP_CHUNKS_PER_QUESTION: int = 4
    MAX_DISTANCE: float = 0.58
    TIMEZONE: str = "Asia/Kolkata"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ALLOWED_ORIGINS: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:8000", "http://127.0.0.1:8000"]
    )
    LOG_MESSAGES: bool = False
    BW_SITE_BASE_URL: str = ""

    # Absolute project paths
    PROJECT_ROOT: Path = PROJECT_ROOT
    BACKEND_DIR: Path = BACKEND_DIR
    KNOWLEDGE_DIR: Path = KNOWLEDGE_DIR
    CORE_KNOWLEDGE_FILE: Path = CORE_KNOWLEDGE_FILE
    OVERRIDES_FILE: Path = OVERRIDES_FILE
    BRAND_DIR: Path = BRAND_DIR
    BRAND_FILE: Path = BRAND_FILE
    SOP_INDEX_FILE: Path = SOP_INDEX_FILE
    SOPS_DIR: Path = SOPS_DIR
    SOPS_CUSTOMER_DIR: Path = SOPS_CUSTOMER_DIR
    SOPS_BACKGROUND_DIR: Path = SOPS_BACKGROUND_DIR
    SOPS_INTERNAL_DIR: Path = SOPS_INTERNAL_DIR
    PROMPTS_DIR: Path = PROMPTS_DIR
    SYSTEM_PROMPT_FILE: Path = SYSTEM_PROMPT_FILE
    DATA_DIR: Path = DATA_DIR
    DATA_EXTRACTED_DIR: Path = DATA_EXTRACTED_DIR
    DATA_CHUNKS_DIR: Path = DATA_CHUNKS_DIR
    DATA_VECTORSTORE_DIR: Path = DATA_VECTORSTORE_DIR
    WIDGET_DIR: Path = WIDGET_DIR

    @field_validator("ANTHROPIC_API_KEY", mode="before")
    @classmethod
    def validate_api_key(cls, value: Any) -> str:
        """Ensure ANTHROPIC_API_KEY is present and non-empty."""
        if not value or not str(value).strip():
            raise ValueError("ANTHROPIC_API_KEY missing in .env")
        return str(value).strip()

    @field_validator("CLAUDE_MODEL", mode="before")
    @classmethod
    def validate_model(cls, value: Any) -> str:
        """Ensure CLAUDE_MODEL is non-empty."""
        if not value or not str(value).strip():
            raise ValueError("CLAUDE_MODEL missing in .env")
        return str(value).strip()

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value: Any) -> list[str]:
        """Parse comma-separated origins into a list of stripped strings."""
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        if isinstance(value, (list, tuple)):
            return [str(item).strip() for item in value if str(item).strip()]
        raise ValueError("ALLOWED_ORIGINS must be a comma-separated string or list")


def load_settings(**kwargs: Any) -> Settings:
    """Instantiate Settings, failing cleanly if required values are missing."""
    return Settings(**kwargs)


settings = load_settings()
