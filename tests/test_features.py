from __future__ import annotations

from app.services.feature_engineering import add_derived_features, build_model_matrix
from app.services.preprocessing import clean_telemetry_frame
from app.services.synthetic_data import generate_synthetic_telemetry


def test_derived_features_are_created() -> None:
    frame = clean_telemetry_frame(generate_synthetic_telemetry(rows=80, seed=4))
    enriched = add_derived_features(frame)
    assert "bytes_per_connection" in enriched.columns
    assert "packet_rate" in enriched.columns
    assert "latency_throughput_ratio" in enriched.columns


def test_model_matrix_is_numeric_and_encoded() -> None:
    frame = clean_telemetry_frame(generate_synthetic_telemetry(rows=80, seed=8))
    matrix, features = build_model_matrix(frame)
    assert len(matrix) == 80
    assert len(features) == len(matrix.columns)
    assert any(column.startswith("protocol_") for column in features)
