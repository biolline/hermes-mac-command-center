from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class Settings(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8765
    action_token: str | None = None
    data_dir: Path = Field(default_factory=lambda: Path(os.getenv("HERMES_MCC_DATA_DIR", "~/.hermes-mac-command-center")).expanduser())
    hermes_command: str = "hermes"
    log_paths: list[Path] = Field(default_factory=lambda: [Path("~/.hermes/logs/gateway.log").expanduser()])
    allow_trigger_cron: bool = False
    action_timeout_seconds: int = 30


def load_settings(config_path: str | Path | None = None, overrides: dict[str, Any] | None = None) -> Settings:
    raw: dict[str, Any] = {}
    if config_path:
        path = Path(config_path).expanduser()
        if path.exists():
            raw = yaml.safe_load(path.read_text()) or {}
    env_token = os.getenv("HERMES_MCC_ACTION_TOKEN")
    if env_token:
        raw["action_token"] = env_token
    if overrides:
        raw.update(overrides)
    if "data_dir" in raw:
        raw["data_dir"] = Path(raw["data_dir"]).expanduser()
    if "log_paths" in raw:
        raw["log_paths"] = [Path(p).expanduser() for p in raw["log_paths"]]
    return Settings(**raw)
