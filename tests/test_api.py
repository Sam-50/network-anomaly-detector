from __future__ import annotations

from app.services.synthetic_data import generate_synthetic_telemetry


def test_health_endpoint(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_synthetic_train_summary_and_export_flow(client) -> None:
    synthetic_response = client.post("/api/data/synthetic", json={"rows": 180, "seed": 13, "anomaly_fraction": 0.08})
    assert synthetic_response.status_code == 200
    assert synthetic_response.json()["records_ingested"] == 180

    train_response = client.post("/api/model/train", json={"contamination": 0.08})
    assert train_response.status_code == 200
    assert train_response.json()["anomaly_count"] > 0

    summary_response = client.get("/api/summary")
    assert summary_response.status_code == 200
    assert summary_response.json()["total_records"] == 180

    export_response = client.get("/api/export/anomalies.csv")
    assert export_response.status_code == 200
    assert "anomaly_score" in export_response.text


def test_upload_endpoint(client) -> None:
    frame = generate_synthetic_telemetry(rows=70, seed=2)
    csv_bytes = frame.to_csv(index=False).encode("utf-8")
    response = client.post("/api/data/upload", files={"file": ("telemetry.csv", csv_bytes, "text/csv")})
    assert response.status_code == 200
    assert response.json()["records_ingested"] == 70
