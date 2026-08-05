import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    APP_ENV: str = "local"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    SQLITE_DB_PATH: str = "data/agent_studio.db"
    LOG_FILE_PATH: str = "data/logs/agent_studio.log"

    def get_env_var(self, var_name: str, default: Optional[str] = None) -> str:
        val = os.getenv(var_name, default)
        if val is None:
            raise ValueError(f"Required environment variable '{var_name}' is not set.")
        return val

    def get_config_path(self, file_name: str) -> Path:
        """Dynamically resolve configuration paths using absolute project root."""
        return PROJECT_ROOT / "configs" / self.APP_ENV / file_name



def load_yaml_config(file_path: Path) -> Dict[str, Any]:
    if not file_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _bootstrap_settings_from_yaml(base_settings: AppSettings) -> AppSettings:
    """Override pydantic defaults with values from app.yaml if available."""
    try:
        app_yaml_path = base_settings.get_config_path("app.yaml")
        yaml_cfg = load_yaml_config(app_yaml_path).get("app", {})
        if "sqlite_db_path" in yaml_cfg:
            base_settings.SQLITE_DB_PATH = yaml_cfg["sqlite_db_path"]
        if "log_file_path" in yaml_cfg:
            base_settings.LOG_FILE_PATH = yaml_cfg["log_file_path"]
    except (FileNotFoundError, Exception):
        pass  # Fall back to pydantic defaults
    return base_settings


settings = _bootstrap_settings_from_yaml(AppSettings())
