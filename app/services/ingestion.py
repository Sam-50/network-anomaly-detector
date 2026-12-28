"""Telemetry ingestion helpers."""

from __future__ import annotations

from io import BytesIO
import uuid

import pandas as pd

from app.db import get_connection
from app.models import NUMERIC_COLUMNS, REQUIRED_COLUMNS


class IngestionError(ValueError):
    """Raised when telemetry data does not match the expected schema."""


def validate_telemetry_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate, coerce, and normalize a telemetry dataframe."""
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise IngestionError(f"Missing required columns: {', '.join(missing)}")

    normalized = frame.copy()
    normalized["timestamp"] = pd.to_datetime(normalized["timestamp"], errors="coerce", utc=False)
    if normalized["timestamp"].isna().any():
        raise IngestionError("One or more timestamps could not be parsed.")

    for column in NUMERIC_COLUMNS:
        normalized[column] = pd.to_numeric(normalized[column], errors="coerce")
    if normalized[NUMERIC_COLUMNS].isna().any().any():
        raise IngestionError("One or more numeric fields contain invalid values.")

    for column in ("source_ip", "destination_ip", "protocol"):
        normalized[column] = normalized[column].astype(str).str.strip()
        if (normalized[column] == "").any():
            raise IngestionError(f"Column '{column}' contains blank values.")

    normalized = normalized[REQUIRED_COLUMNS].sort_values("timestamp").reset_index(drop=True)
    normalized["timestamp"] = normalized["timestamp"].dt.strftime("%Y-%m-%dT%H:%M:%S")
    return normalized


def load_csv_bytes(payload: bytes) -> pd.DataFrame:
    """Load and validate CSV content."""
    try:
        frame = pd.read_csv(BytesIO(payload))
    except Exception as exc:
        raise IngestionError("Failed to parse CSV content.") from exc
    return validate_telemetry_frame(frame)


def ingest_dataframe(frame: pd.DataFrame) -> tuple[int, str]:
    """Store validated telemetry into SQLite."""
    validated = validate_telemetry_frame(frame)
    batch_id = uuid.uuid4().hex[:12]
    records = [
        (
            row.timestamp,
            row.source_ip,
            row.destination_ip,
            row.protocol,
            int(row.packet_count),
            float(row.byte_count),
            float(row.avg_packet_size),
            float(row.latency_ms),
            float(row.jitter_ms),
            float(row.packet_loss_pct),
            float(row.throughput_mbps),
            int(row.connection_count),
            int(row.error_count),
            batch_id,
        )
        for row in validated.itertuples(index=False)
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO telemetry_raw (
                timestamp, source_ip, destination_ip, protocol, packet_count,
                byte_count, avg_packet_size, latency_ms, jitter_ms, packet_loss_pct,
                throughput_mbps, connection_count, error_count, ingestion_batch
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            records,
        )
    return len(validated), batch_id
