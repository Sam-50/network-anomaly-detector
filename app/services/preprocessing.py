"""Preprocessing and feature preparation."""

from __future__ import annotations

import pandas as pd


def clean_telemetry_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values conservatively and normalize simple categories."""
    cleaned = frame.copy()
    cleaned["timestamp"] = pd.to_datetime(cleaned["timestamp"], errors="coerce")
    cleaned = cleaned.dropna(subset=["timestamp"]).sort_values("timestamp")

    numeric_columns = cleaned.select_dtypes(include=["number"]).columns.tolist()
    for column in numeric_columns:
        cleaned[column] = cleaned[column].fillna(cleaned[column].median())

    for column in ("protocol", "source_ip", "destination_ip"):
        cleaned[column] = cleaned[column].fillna("unknown").astype(str).str.upper()

    return cleaned.reset_index(drop=True)
