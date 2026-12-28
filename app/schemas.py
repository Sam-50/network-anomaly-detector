"""Pydantic schemas for API responses."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    app_name: str


class IngestionResponse(BaseModel):
    message: str
    records_ingested: int
    batch_id: str


class SyntheticRequest(BaseModel):
    rows: int = Field(default=500, ge=50, le=10000)
    seed: int = Field(default=42, ge=0)
    anomaly_fraction: float = Field(default=0.08, ge=0.01, le=0.25)


class TrainingRequest(BaseModel):
    contamination: float = Field(default=0.08, gt=0.0, lt=0.5)


class TrainingResponse(BaseModel):
    run_id: int
    record_count: int
    anomaly_count: int
    anomaly_rate: float
    message: str


class SummaryResponse(BaseModel):
    total_records: int
    total_anomalies: int
    anomaly_rate: float
    protocol_distribution: dict[str, int]
    severity_distribution: dict[str, int]
    latest_run: dict[str, Any] | None
