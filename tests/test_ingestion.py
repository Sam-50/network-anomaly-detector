from __future__ import annotations

import pytest

from app.services.ingestion import IngestionError, ingest_dataframe, validate_telemetry_frame
from app.services.synthetic_data import generate_synthetic_telemetry


def test_validate_telemetry_frame_accepts_valid_data() -> None:
    frame = generate_synthetic_telemetry(rows=60, seed=7)
    validated = validate_telemetry_frame(frame)
    assert len(validated) == 60
    assert validated["timestamp"].is_monotonic_increasing


def test_validate_telemetry_frame_rejects_missing_column() -> None:
    frame = generate_synthetic_telemetry(rows=60, seed=7).drop(columns=["protocol"])
    with pytest.raises(IngestionError):
        validate_telemetry_frame(frame)


def test_ingest_dataframe_returns_count_and_batch_id() -> None:
    frame = generate_synthetic_telemetry(rows=75, seed=5)
    count, batch_id = ingest_dataframe(frame)
    assert count == 75
    assert len(batch_id) == 12
