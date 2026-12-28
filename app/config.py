"""Application configuration helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import os


@dataclass(slots=True)
class Settings:
    """Runtime configuration derived from environment variables."""

    base_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent)
    app_name: str = "AI-Powered Network Anomaly Detection System"
    random_seed: int = 42

    @property
    def database_path(self) -> Path:
        db_value = os.getenv("NETWORK_ANOMALY_DB")
        path = Path(db_value) if db_value else self.base_dir / "data" / "network_anomaly.db"
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def sample_data_dir(self) -> Path:
        path = self.base_dir / "data" / "sample_data"
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def model_dir(self) -> Path:
        path = self.base_dir / "data" / "models"
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
