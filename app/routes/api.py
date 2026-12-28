"""JSON API routes."""

from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from app.schemas import IngestionResponse, SummaryResponse, SyntheticRequest, TrainingRequest, TrainingResponse
from app.services.anomaly_model import export_anomalies_frame, fetch_anomalies, fetch_runs, fetch_summary, train_model
from app.services.ingestion import IngestionError, ingest_dataframe, load_csv_bytes
from app.services.reporting import dataframe_to_csv_bytes, dataframe_to_json_bytes
from app.services.synthetic_data import generate_synthetic_telemetry


router = APIRouter(prefix="/api", tags=["api"])


@router.post("/data/upload", response_model=IngestionResponse)
async def upload_csv(file: UploadFile = File(...)) -> IngestionResponse:
    """Upload CSV telemetry data."""
    payload = await file.read()
    try:
        frame = load_csv_bytes(payload)
        count, batch_id = ingest_dataframe(frame)
    except IngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return IngestionResponse(message="Telemetry CSV uploaded successfully.", records_ingested=count, batch_id=batch_id)


@router.post("/data/synthetic", response_model=IngestionResponse)
def generate_synthetic(request: SyntheticRequest) -> IngestionResponse:
    """Generate and ingest synthetic network telemetry."""
    frame = generate_synthetic_telemetry(
        rows=request.rows,
        seed=request.seed,
        anomaly_fraction=request.anomaly_fraction,
    )
    count, batch_id = ingest_dataframe(frame)
    return IngestionResponse(message="Synthetic telemetry generated successfully.", records_ingested=count, batch_id=batch_id)


@router.post("/model/train", response_model=TrainingResponse)
def retrain_model(request: TrainingRequest) -> TrainingResponse:
    """Train or retrain the anomaly detector."""
    try:
        result = train_model(contamination=request.contamination)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return TrainingResponse(
        run_id=result.run_id,
        record_count=result.record_count,
        anomaly_count=result.anomaly_count,
        anomaly_rate=result.anomaly_rate,
        message="Anomaly model trained successfully.",
    )


@router.get("/anomalies")
def get_anomalies(
    limit: int = 100,
    protocol: str | None = None,
    severity: str | None = None,
    source_ip: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[dict[str, object]]:
    """Retrieve anomaly results."""
    return fetch_anomalies(limit, protocol, severity, source_ip, start_date, end_date).to_dict(orient="records")


@router.get("/summary", response_model=SummaryResponse)
def get_summary() -> SummaryResponse:
    """Return project summary statistics."""
    return SummaryResponse(**fetch_summary())


@router.get("/runs")
def get_runs() -> list[dict[str, object]]:
    """Return recent model training runs."""
    return fetch_runs()


@router.get("/export/anomalies.json")
def export_anomalies_json() -> Response:
    """Export anomaly results as JSON."""
    payload = dataframe_to_json_bytes(export_anomalies_frame())
    return Response(content=payload, media_type="application/json")


@router.get("/export/anomalies.csv")
def export_anomalies_csv() -> Response:
    """Export anomaly results as CSV."""
    payload = dataframe_to_csv_bytes(export_anomalies_frame())
    return Response(content=payload, media_type="text/csv")
