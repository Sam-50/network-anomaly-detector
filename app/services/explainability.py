"""Human-readable anomaly explanations."""

from __future__ import annotations

import pandas as pd


def summarize_deviation(row: pd.Series, baseline_means: pd.Series) -> str:
    """Create an honest explanation from large feature deviations."""
    indicators: list[str] = []
    if row["latency_ms"] > baseline_means["latency_ms"] * 1.8:
        indicators.append("unusually high latency")
    if row["throughput_mbps"] > baseline_means["throughput_mbps"] * 1.8:
        indicators.append("sudden throughput spike")
    if row["packet_loss_pct"] > max(3.0, baseline_means["packet_loss_pct"] * 2):
        indicators.append("elevated packet loss")
    if row["connection_count"] > baseline_means["connection_count"] * 1.8:
        indicators.append("abnormal connection count")
    if row["error_count"] > baseline_means["error_count"] * 2 and row["error_count"] >= 5:
        indicators.append("higher than expected error volume")
    if not indicators:
        indicators.append("multiple feature values differ from the learned baseline")
    return "Likely unusual feature pattern detected: " + ", ".join(indicators) + "."
