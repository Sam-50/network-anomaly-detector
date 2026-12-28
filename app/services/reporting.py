"""Reporting and export helpers."""

from __future__ import annotations

from io import StringIO
import json

import pandas as pd


def dataframe_to_json_bytes(frame: pd.DataFrame) -> bytes:
    """Serialize anomaly results to UTF-8 JSON."""
    return json.dumps(frame.to_dict(orient="records"), indent=2, default=str).encode("utf-8")


def dataframe_to_csv_bytes(frame: pd.DataFrame) -> bytes:
    """Serialize anomaly results to UTF-8 CSV."""
    buffer = StringIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")
