"""SQLite database utilities."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.config import settings


SCHEMA = """
CREATE TABLE IF NOT EXISTS telemetry_raw (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    source_ip TEXT NOT NULL,
    destination_ip TEXT NOT NULL,
    protocol TEXT NOT NULL,
    packet_count INTEGER NOT NULL,
    byte_count REAL NOT NULL,
    avg_packet_size REAL NOT NULL,
    latency_ms REAL NOT NULL,
    jitter_ms REAL NOT NULL,
    packet_loss_pct REAL NOT NULL,
    throughput_mbps REAL NOT NULL,
    connection_count INTEGER NOT NULL,
    error_count INTEGER NOT NULL,
    ingestion_batch TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS model_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    record_count INTEGER NOT NULL,
    anomaly_count INTEGER NOT NULL DEFAULT 0,
    contamination REAL NOT NULL,
    features_json TEXT NOT NULL,
    metrics_json TEXT NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS anomaly_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    telemetry_id INTEGER NOT NULL,
    anomaly_label INTEGER NOT NULL,
    anomaly_score REAL NOT NULL,
    severity TEXT NOT NULL,
    explanation TEXT NOT NULL,
    recommendation TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(run_id) REFERENCES model_runs(id),
    FOREIGN KEY(telemetry_id) REFERENCES telemetry_raw(id)
);
"""


def get_database_path() -> Path:
    """Return the configured SQLite database path."""
    return settings.database_path


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with dictionary-like rows."""
    connection = sqlite3.connect(get_database_path())
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_db() -> None:
    """Initialize the database schema."""
    with get_connection() as connection:
        connection.executescript(SCHEMA)
