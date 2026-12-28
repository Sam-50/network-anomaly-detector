"""Feature engineering for network telemetry."""

from __future__ import annotations

import pandas as pd


FEATURE_COLUMNS = [
    "packet_count",
    "byte_count",
    "avg_packet_size",
    "latency_ms",
    "jitter_ms",
    "packet_loss_pct",
    "throughput_mbps",
    "connection_count",
    "error_count",
    "bytes_per_connection",
    "packet_rate",
    "abnormal_loss_indicator",
    "latency_throughput_ratio",
    "hour_of_day",
]


def add_derived_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Create interpretable network-oriented derived features."""
    enriched = frame.copy()
    enriched["bytes_per_connection"] = enriched["byte_count"] / enriched["connection_count"].clip(lower=1)
    enriched["packet_rate"] = enriched["packet_count"] / 5.0
    enriched["abnormal_loss_indicator"] = (enriched["packet_loss_pct"] >= 3.0).astype(int)
    enriched["latency_throughput_ratio"] = enriched["latency_ms"] / enriched["throughput_mbps"].clip(lower=0.1)
    enriched["hour_of_day"] = pd.to_datetime(enriched["timestamp"]).dt.hour
    return enriched


def build_model_matrix(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Build a fully numeric matrix for anomaly detection."""
    enriched = add_derived_features(frame)
    base = enriched[FEATURE_COLUMNS + ["protocol"]].copy()
    encoded = pd.get_dummies(base, columns=["protocol"], prefix="protocol")
    feature_names = encoded.columns.tolist()
    return encoded, feature_names
