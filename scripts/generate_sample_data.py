"""Generate a sample telemetry CSV file for demos."""

from __future__ import annotations

from pathlib import Path

from app.services.synthetic_data import generate_synthetic_telemetry


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "data" / "sample_data" / "generated_demo.csv"
    frame = generate_synthetic_telemetry(rows=300, seed=42, anomaly_fraction=0.08)
    frame.to_csv(output, index=False)
    print(f"Sample data written to {output}")


if __name__ == "__main__":
    main()
