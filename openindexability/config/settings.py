"""Runtime settings, thresholds, and optional YAML config loading."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

USER_AGENT = "OpenIndexabilityBot/0.1 (+https://github.com/YOUR-USERNAME/openindexability)"


class Thresholds(BaseModel):
    """Tunable thresholds for metadata length checks."""

    title_min_length: int = 20
    title_max_length: int = 65
    meta_description_min_length: int = 50
    meta_description_max_length: int = 160
    thin_content_word_count: int = 150


class ChecksToggle(BaseModel):
    """Enable/disable whole check categories."""

    # ``schema`` shadows a BaseModel attribute, so expose it via an alias and
    # store it on a differently-named field.
    model_config = ConfigDict(populate_by_name=True)

    sitemap: bool = True
    robots: bool = True
    indexability: bool = True
    canonical: bool = True
    metadata: bool = True
    schema_: bool = Field(default=True, alias="schema")
    ai_readiness: bool = True


class Settings(BaseModel):
    """Top-level settings for an audit run."""

    target: str | None = None
    max_urls: int = 1000
    concurrency: int = 10
    timeout: float = 15.0
    retries: int = 2
    max_redirects: int = 10
    respect_robots: bool = True
    user_agent: str = USER_AGENT

    ai_enabled: bool = False
    ai_provider: str | None = None

    output_dir: Path = Path("openindexability-output")
    debug: bool = False

    checks: ChecksToggle = Field(default_factory=ChecksToggle)
    thresholds: Thresholds = Field(default_factory=Thresholds)


def load_settings(config_path: str | Path | None = None, **overrides: Any) -> Settings:
    """Load settings from an optional YAML file, then apply CLI overrides.

    Overrides whose value is ``None`` are ignored so CLI defaults do not stomp
    on values provided in the config file.
    """
    data: dict[str, Any] = {}
    if config_path is not None:
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(loaded, dict):
            raise ValueError("Config file must contain a YAML mapping at the top level.")
        data.update(loaded)

    for key, value in overrides.items():
        if value is not None:
            data[key] = value

    return Settings(**data)
