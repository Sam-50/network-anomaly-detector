from __future__ import annotations

from pathlib import Path
import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def isolated_database(tmp_path: Path) -> None:
    db_path = tmp_path / "test_network_anomaly.db"
    os.environ["NETWORK_ANOMALY_DB"] = str(db_path)

    from app.db import init_db

    init_db()
    yield
    os.environ.pop("NETWORK_ANOMALY_DB", None)


@pytest.fixture()
def client() -> TestClient:
    from app.main import create_app

    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
