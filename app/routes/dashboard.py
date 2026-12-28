"""Dashboard routes rendered with Jinja2."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.services.anomaly_model import fetch_anomalies, fetch_runs, fetch_summary, load_telemetry_frame


router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory=str(settings.base_dir / "app" / "templates"))


def _chart_context() -> dict[str, object]:
    telemetry = load_telemetry_frame()
    anomalies = fetch_anomalies(limit=500)
    if telemetry.empty:
        return {"timeline_json": "[]", "protocol_json": "[]", "scores_json": "[]"}

    timeline = telemetry[["timestamp", "throughput_mbps", "latency_ms", "packet_loss_pct"]].to_json(orient="records")
    protocol = (
        telemetry["protocol"]
        .value_counts()
        .rename_axis("protocol")
        .reset_index(name="count")
    )
    scores = anomalies[["timestamp", "anomaly_score", "severity"]] if not anomalies.empty else anomalies
    return {
        "timeline_json": timeline,
        "protocol_json": protocol.to_json(orient="records"),
        "scores_json": scores.to_json(orient="records", date_format="iso"),
    }


@router.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    """Render the main dashboard."""
    context = {
        "request": request,
        "summary": fetch_summary(),
        "recent_anomalies": fetch_anomalies(limit=20).to_dict(orient="records"),
        **_chart_context(),
    }
    return templates.TemplateResponse("index.html", context)


@router.get("/anomalies", response_class=HTMLResponse)
def anomalies_page(
    request: Request,
    protocol: str | None = None,
    severity: str | None = None,
    source_ip: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> HTMLResponse:
    """Render the anomaly results table."""
    anomalies = fetch_anomalies(
        limit=200,
        protocol=protocol,
        severity=severity,
        source_ip=source_ip,
        start_date=start_date,
        end_date=end_date,
    )
    return templates.TemplateResponse(
        "anomalies.html",
        {
            "request": request,
            "anomalies": anomalies.to_dict(orient="records"),
            "filters": {
                "protocol": protocol or "",
                "severity": severity or "",
                "source_ip": source_ip or "",
                "start_date": start_date or "",
                "end_date": end_date or "",
            },
        },
    )


@router.get("/runs", response_class=HTMLResponse)
def runs_page(request: Request) -> HTMLResponse:
    """Render recent model runs."""
    return templates.TemplateResponse("runs.html", {"request": request, "runs": fetch_runs()})
