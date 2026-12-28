# AI-Powered Network Anomaly Detection System

## Project Overview
This project is a final-year Computer Science system that combines network telemetry monitoring with unsupervised machine learning. It ingests telemetry records, stores them in SQLite, engineers network-oriented features, trains an IsolationForest model to learn normal behavior, flags unusual observations, and presents results through a FastAPI API and local web dashboard.

## Motivation
Traditional monitoring often depends on fixed thresholds such as "alert when latency exceeds X ms." That approach can miss subtle changes in behavior or generate too many alerts during normal busy periods. This project demonstrates how learned anomaly detection can complement threshold-based monitoring by identifying telemetry windows that differ from established patterns.

## Problem Statement
Network operations teams need practical ways to identify unusual events such as bandwidth spikes, packet loss increases, latency surges, protocol distribution changes, and abnormal connection bursts. Static thresholds alone are not always flexible enough. This system addresses that gap by learning from telemetry patterns and flagging observations that appear unusual relative to prior behavior.

## Architecture Overview
- `app/main.py`: FastAPI entry point and route registration
- `app/db.py`: SQLite schema and connection helpers
- `app/services/ingestion.py`: CSV validation and ingestion
- `app/services/synthetic_data.py`: reproducible synthetic telemetry generation
- `app/services/preprocessing.py`: cleaning and normalization
- `app/services/feature_engineering.py`: derived network features and model matrix
- `app/services/anomaly_model.py`: IsolationForest training, scoring, persistence, and summaries
- `app/services/explainability.py`: honest explanation heuristics
- `app/services/recommendations.py`: severity and operator guidance
- `app/routes/api.py`: upload, generate, train, summary, export, and run-history endpoints
- `app/routes/dashboard.py`: dashboard pages and filters

## Why Anomaly Detection Matters in Network Monitoring
- Networks change over time because usage patterns, protocols, and demand profiles change.
- Learned baselines can highlight unusual telemetry windows that fixed thresholds might miss.
- An anomaly is a signal for investigation, not proof of an attack or outage root cause.
- Human-readable summaries help bridge machine learning outputs with NOC-style workflows.

## Why IsolationForest Was Chosen
IsolationForest is a strong baseline for this project because it:
- works well for unsupervised anomaly detection
- handles mixed telemetry features after encoding
- is relatively simple to explain in a university project
- avoids requiring labeled attack datasets
- is practical enough to swap out later for alternatives such as One-Class SVM or Local Outlier Factor

## Features Implemented
- CSV upload with schema validation
- Synthetic telemetry generation with configurable seed and anomaly fraction
- SQLite persistence for raw telemetry, model runs, and anomaly results
- Preprocessing and derived network features
- IsolationForest anomaly detection
- Human-readable explanations and severity recommendations
- FastAPI dashboard with charts, filters, and run history
- JSON and CSV anomaly export
- Unit and API test coverage with `pytest`

## Setup Instructions
### 1. Create a virtual environment
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
python -m pip install -r requirements.txt
```

### 3. Run the application
```powershell
uvicorn app.main:app --reload
```

Open:
- Dashboard: `http://127.0.0.1:8000/`
- API docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Typical Demo Workflow
### Generate synthetic telemetry
```powershell
curl -X POST http://127.0.0.1:8000/api/data/synthetic -H "Content-Type: application/json" -d "{\"rows\":500,\"seed\":42,\"anomaly_fraction\":0.08}"
```

### Upload telemetry from CSV
```powershell
curl -X POST http://127.0.0.1:8000/api/data/upload -F "file=@data/sample_data/sample_network_telemetry.csv"
```

### Retrain the anomaly model
```powershell
curl -X POST http://127.0.0.1:8000/api/model/train -H "Content-Type: application/json" -d "{\"contamination\":0.08}"
```

### Retrieve summary statistics
```powershell
curl http://127.0.0.1:8000/api/summary
```

### Export anomaly results
```powershell
curl http://127.0.0.1:8000/api/export/anomalies.json
curl http://127.0.0.1:8000/api/export/anomalies.csv
```

## Running Tests
```powershell
python -m pytest
```

## What Is Measured vs Inferred
- Measured directly: throughput, latency, jitter, packet loss, protocol counts, byte counts, packet counts, connection counts, and anomaly scores.
- Inferred heuristically: severity levels, explanation summaries, and recommendations.
- Not claimed: definitive attack attribution, root cause certainty, or proof that an anomaly is malicious.

## Project Limitations
- The first version uses CSV ingestion or synthetic telemetry rather than live packet capture.
- Explanations are heuristic summaries, not causal analysis.
- SQLite is suitable for a student project baseline but not a large-scale NOC deployment.
- IsolationForest is a baseline model and may need tuning for different traffic environments.
- Protocol distribution shifts are approximated through feature patterns rather than a dedicated statistical drift detector.

## Future Improvements
- Add streaming ingestion from message queues or telemetry collectors
- Introduce TimescaleDB or PostgreSQL for larger historical data retention
- Support additional anomaly detectors and comparative evaluation
- Add time-window aggregation and seasonal behavior modeling
- Integrate notification channels such as email or Slack
- Add operator annotations to improve future supervised evaluation

## Final Academic Note
This system demonstrates anomaly detection for network monitoring, but an anomaly does not automatically imply malicious activity. It indicates that observed telemetry differs from the learned baseline and should be reviewed with operational context.
