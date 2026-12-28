"""Severity assignment and recommendation generation."""

from __future__ import annotations


def classify_severity(anomaly_score: float, latency_ms: float, packet_loss_pct: float) -> str:
    """
    Classify anomaly severity using simple heuristics.

    IsolationForest marks more anomalous points with lower decision_function values.
    We combine that with visible service degradation indicators so severity remains explainable.
    """
    if anomaly_score <= -0.12 or packet_loss_pct >= 8 or latency_ms >= 180:
        return "high"
    if anomaly_score <= -0.05 or packet_loss_pct >= 3 or latency_ms >= 100:
        return "medium"
    return "low"


def recommend_action(severity: str, explanation: str) -> str:
    """Translate anomaly context into a plain-language recommendation."""
    if "packet loss" in explanation.lower():
        return f"{severity.title()} severity indicator: inspect interface health, congestion, and retransmission trends."
    if "throughput spike" in explanation.lower():
        return f"{severity.title()} severity indicator: review traffic burst sources and confirm whether the surge matches expected demand."
    if "latency" in explanation.lower():
        return f"{severity.title()} severity indicator: review path utilization and queueing delays for possible congestion symptoms."
    return f"{severity.title()} severity indicator: compare this window with recent protocol mix and endpoint behavior before escalating."
