"""Synthetic network telemetry generation."""

from __future__ import annotations

from datetime import datetime, timedelta
import ipaddress
from random import Random

import pandas as pd

from app.models import REQUIRED_COLUMNS


PROTOCOLS = ["TCP", "UDP", "ICMP", "DNS", "HTTP", "HTTPS"]


def _random_ip(rng: Random, private_block: str) -> str:
    network = ipaddress.ip_network(private_block)
    return str(network[rng.randint(2, network.num_addresses - 2)])


def generate_synthetic_telemetry(
    rows: int = 500,
    seed: int = 42,
    anomaly_fraction: float = 0.08,
) -> pd.DataFrame:
    """Generate realistic synthetic telemetry with mixed anomaly types."""
    rng = Random(seed)
    start = datetime(2026, 1, 1, 8, 0, 0)
    anomaly_count = max(1, int(rows * anomaly_fraction))
    anomaly_indices = set(rng.sample(range(rows), anomaly_count))
    records: list[dict[str, object]] = []

    for idx in range(rows):
        timestamp = start + timedelta(minutes=5 * idx)
        protocol = rng.choices(PROTOCOLS, weights=[30, 20, 5, 8, 10, 27], k=1)[0]
        connection_count = rng.randint(12, 85)
        throughput = round(rng.uniform(20.0, 180.0), 2)
        latency = round(rng.uniform(10.0, 85.0), 2)
        jitter = round(rng.uniform(1.0, 15.0), 2)
        packet_loss = round(rng.uniform(0.0, 1.8), 2)
        packet_count = rng.randint(1000, 12000)
        avg_packet_size = round(rng.uniform(400.0, 1300.0), 2)
        byte_count = round(packet_count * avg_packet_size, 2)
        error_count = rng.randint(0, 4)

        if idx in anomaly_indices:
            anomaly_type = rng.choice(
                ["traffic_spike", "latency_surge", "packet_loss", "protocol_shift", "connection_burst"]
            )
            if anomaly_type == "traffic_spike":
                throughput = round(rng.uniform(250.0, 650.0), 2)
                packet_count = rng.randint(18000, 60000)
                byte_count = round(packet_count * rng.uniform(800.0, 1450.0), 2)
            elif anomaly_type == "latency_surge":
                latency = round(rng.uniform(150.0, 350.0), 2)
                jitter = round(rng.uniform(20.0, 80.0), 2)
            elif anomaly_type == "packet_loss":
                packet_loss = round(rng.uniform(5.0, 20.0), 2)
                error_count = rng.randint(6, 30)
            elif anomaly_type == "protocol_shift":
                protocol = rng.choice(["ICMP", "DNS"])
                throughput = round(rng.uniform(140.0, 280.0), 2)
            elif anomaly_type == "connection_burst":
                connection_count = rng.randint(130, 320)
                packet_count = rng.randint(15000, 45000)
                byte_count = round(packet_count * rng.uniform(600.0, 1200.0), 2)

        records.append(
            {
                "timestamp": timestamp.isoformat(),
                "source_ip": _random_ip(rng, "10.0.0.0/24"),
                "destination_ip": _random_ip(rng, "172.16.0.0/24"),
                "protocol": protocol,
                "packet_count": packet_count,
                "byte_count": byte_count,
                "avg_packet_size": avg_packet_size,
                "latency_ms": latency,
                "jitter_ms": jitter,
                "packet_loss_pct": packet_loss,
                "throughput_mbps": throughput,
                "connection_count": connection_count,
                "error_count": error_count,
            }
        )

    frame = pd.DataFrame(records)
    return frame[REQUIRED_COLUMNS]
