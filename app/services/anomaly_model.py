"""IsolationForest-based anomaly detection service."""

from __future__ import annotations

from datetime import UTC, datetime
import json

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.config import settings
from app.db import get_connection
from app.models import TrainingResult
from app.services.explainability import summarize_deviation
from app.services.feature_engineering import build_model_matrix
from app.services.preprocessing import clean_telemetry_frame
from app.services.recommendations import classify_severity, recommend_action


MODEL_PATH = settings.model_dir / "isolation_forest.joblib"


def load_telemetry_frame() -> pd.DataFrame:
    """Load all ingested telemetry records."""
    with get_connection() as connection:
        frame = pd.read_sql_query("SELECT * FROM telemetry_raw ORDER BY timestamp", connection)
    return frame


def _persist_model(pipeline: Pipeline, feature_names: list[str]) -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": pipeline, "feature_names": feature_names}, MODEL_PATH)


def _create_model(contamination: float) -> Pipeline:
    return Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "detector",
                IsolationForest(
                    contamination=contamination,
                    random_state=settings.random_seed,
                    n_estimators=200,
                ),
            ),
        ]
    )


def train_model(contamination: float = 0.08) -> TrainingResult:
    """Train IsolationForest, score records, and persist anomalies."""
    frame = load_telemetry_frame()
    if len(frame) < 50:
        raise ValueError("At least 50 telemetry records are required before training.")

    cleaned = clean_telemetry_frame(frame)
    matrix, feature_names = build_model_matrix(cleaned)
    pipeline = _create_model(contamination)
    start_time = datetime.now(UTC).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO model_runs (started_at, record_count, anomaly_count, contamination, features_json, metrics_json, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (start_time, len(cleaned), 0, contamination, json.dumps(feature_names), json.dumps({}), "IsolationForest baseline"),
        )
        run_id = int(cursor.lastrowid)

    transformed = pipeline.named_steps["scaler"].fit_transform(matrix)
    detector = pipeline.named_steps["detector"]
    detector.fit(transformed)
    predicted = detector.predict(transformed)
    scores = detector.decision_function(transformed)
    baseline_means = cleaned[["latency_ms", "throughput_mbps", "packet_loss_pct", "connection_count", "error_count"]].mean()

    anomalies: list[tuple[int, int, int, float, str, str, str]] = []
    anomaly_count = 0
    for index, (label, score) in enumerate(zip(predicted, scores, strict=True)):
        if label != -1:
            continue
        anomaly_count += 1
        row = cleaned.iloc[index]
        explanation = summarize_deviation(row, baseline_means)
        severity = classify_severity(float(score), float(row["latency_ms"]), float(row["packet_loss_pct"]))
        recommendation = recommend_action(severity, explanation)
        anomalies.append((run_id, int(row["id"]), int(label), float(score), severity, explanation, recommendation))

    metrics = {
        "model_type": "IsolationForest",
        "anomaly_rate": round(anomaly_count / len(cleaned), 4),
        "feature_count": len(feature_names),
    }

    with get_connection() as connection:
        connection.execute("DELETE FROM anomaly_results WHERE run_id = ?", (run_id,))
        if anomalies:
            connection.executemany(
                """
                INSERT INTO anomaly_results (
                    run_id, telemetry_id, anomaly_label, anomaly_score, severity, explanation, recommendation
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                anomalies,
            )
        connection.execute(
            "UPDATE model_runs SET finished_at = ?, anomaly_count = ?, metrics_json = ? WHERE id = ?",
            (datetime.now(UTC).isoformat(), anomaly_count, json.dumps(metrics), run_id),
        )

    _persist_model(pipeline, feature_names)
    return TrainingResult(
        run_id=run_id,
        record_count=len(cleaned),
        anomaly_count=anomaly_count,
        anomaly_rate=anomaly_count / len(cleaned),
    )


def fetch_anomalies(
    limit: int = 100,
    protocol: str | None = None,
    severity: str | None = None,
    source_ip: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    """Return anomaly results joined with telemetry context."""
    query = """
    SELECT
        ar.id, ar.run_id, ar.telemetry_id, tr.timestamp, tr.source_ip, tr.destination_ip,
        tr.protocol, tr.throughput_mbps, tr.latency_ms, tr.packet_loss_pct,
        ar.anomaly_score, ar.severity, ar.explanation, ar.recommendation
    FROM anomaly_results ar
    JOIN telemetry_raw tr ON tr.id = ar.telemetry_id
    WHERE 1=1
    """
    params: list[object] = []
    if protocol:
        query += " AND tr.protocol = ?"
        params.append(protocol.upper())
    if severity:
        query += " AND ar.severity = ?"
        params.append(severity.lower())
    if source_ip:
        query += " AND tr.source_ip = ?"
        params.append(source_ip)
    if start_date:
        query += " AND tr.timestamp >= ?"
        params.append(start_date)
    if end_date:
        query += " AND tr.timestamp <= ?"
        params.append(end_date)
    query += " ORDER BY tr.timestamp DESC LIMIT ?"
    params.append(limit)

    with get_connection() as connection:
        frame = pd.read_sql_query(query, connection, params=params, parse_dates=["timestamp"])
    return frame


def fetch_runs() -> list[dict[str, object]]:
    """Return model training runs."""
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM model_runs ORDER BY id DESC").fetchall()
    runs: list[dict[str, object]] = []
    for row in rows:
        runs.append(
            {
                "id": row["id"],
                "started_at": row["started_at"],
                "finished_at": row["finished_at"],
                "record_count": row["record_count"],
                "anomaly_count": row["anomaly_count"],
                "contamination": row["contamination"],
                "features": json.loads(row["features_json"]),
                "metrics": json.loads(row["metrics_json"]),
            }
        )
    return runs


def fetch_summary() -> dict[str, object]:
    """Compute dashboard summary statistics."""
    with get_connection() as connection:
        total_records = connection.execute("SELECT COUNT(*) FROM telemetry_raw").fetchone()[0]
        total_anomalies = connection.execute("SELECT COUNT(*) FROM anomaly_results").fetchone()[0]
        protocol_rows = connection.execute(
            "SELECT protocol, COUNT(*) AS total FROM telemetry_raw GROUP BY protocol ORDER BY total DESC"
        ).fetchall()
        severity_rows = connection.execute(
            "SELECT severity, COUNT(*) AS total FROM anomaly_results GROUP BY severity ORDER BY total DESC"
        ).fetchall()
        latest_run = connection.execute("SELECT * FROM model_runs ORDER BY id DESC LIMIT 1").fetchone()

    return {
        "total_records": total_records,
        "total_anomalies": total_anomalies,
        "anomaly_rate": round((total_anomalies / total_records) if total_records else 0.0, 4),
        "protocol_distribution": {row["protocol"]: row["total"] for row in protocol_rows},
        "severity_distribution": {row["severity"]: row["total"] for row in severity_rows},
        "latest_run": (
            {
                "id": latest_run["id"],
                "started_at": latest_run["started_at"],
                "finished_at": latest_run["finished_at"],
                "record_count": latest_run["record_count"],
                "anomaly_count": latest_run["anomaly_count"],
            }
            if latest_run
            else None
        ),
    }


def export_anomalies_frame() -> pd.DataFrame:
    """Return all anomaly results for export."""
    return fetch_anomalies(limit=10000)
