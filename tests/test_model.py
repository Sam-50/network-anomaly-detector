from __future__ import annotations

import pytest

from app.services.anomaly_model import fetch_anomalies, train_model
from app.services.ingestion import ingest_dataframe
from app.services.synthetic_data import generate_synthetic_telemetry


def test_train_model_detects_anomalies() -> None:
    frame = generate_synthetic_telemetry(rows=220, seed=11, anomaly_fraction=0.1)
    ingest_dataframe(frame)
    result = train_model(contamination=0.1)
    anomalies = fetch_anomalies(limit=50)
    assert result.record_count == 220
    assert result.anomaly_count > 0
    assert not anomalies.empty


def test_train_model_requires_minimum_records() -> None:
    frame = generate_synthetic_telemetry(rows=40, seed=3)
    ingest_dataframe(frame)
    with pytest.raises(ValueError):
        train_model()
