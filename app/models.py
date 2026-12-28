"""Lightweight project models and constants."""

from __future__ import annotations

from dataclasses import dataclass


REQUIRED_COLUMNS = [
    "timestamp",
    "source_ip",
    "destination_ip",
    "protocol",
    "packet_count",
    "byte_count",
    "avg_packet_size",
    "latency_ms",
    "jitter_ms",
    "packet_loss_pct",
    "throughput_mbps",
    "connection_count",
    "error_count",
]


NUMERIC_COLUMNS = [
    "packet_count",
    "byte_count",
    "avg_packet_size",
    "latency_ms",
    "jitter_ms",
    "packet_loss_pct",
    "throughput_mbps",
    "connection_count",
    "error_count",
]


@dataclass(slots=True)
class TrainingResult:
    """Summary returned after model training."""

    run_id: int
    record_count: int
    anomaly_count: int
    anomaly_rate: float
