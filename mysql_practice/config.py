from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path


APP_DIR_NAME = "MySQLPracticeCLI"
CONFIG_FILE_NAME = "config.json"
PROGRESS_FILE_NAME = "progress.json"


@dataclass
class ConnectionConfig:
    host: str
    port: int
    user: str
    password: str
    database: str


def get_app_dir() -> Path:
    base_dir = Path(os.environ.get("APPDATA", Path.home()))
    app_dir = base_dir / APP_DIR_NAME
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_config_path() -> Path:
    return get_app_dir() / CONFIG_FILE_NAME


def get_progress_path() -> Path:
    return get_app_dir() / PROGRESS_FILE_NAME


def load_connection_config() -> ConnectionConfig | None:
    config_path = get_config_path()
    if not config_path.exists():
        return None

    raw = json.loads(config_path.read_text(encoding="utf-8"))
    return ConnectionConfig(**raw)


def save_connection_config(config: ConnectionConfig) -> None:
    config_path = get_config_path()
    config_path.write_text(
        json.dumps(asdict(config), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
