"""Replicate image/video generation adapter using the official HTTP API.

Each model has its own input schema. Pass model-specific controls as JSON in
MEDIA_DEFAULT_INPUT_JSON or from the UI; the prompt is always set server-side.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any

import requests

API_BASE = "https://api.replicate.com/v1"
MODEL_PATTERN = re.compile(r"^[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+$")


class MediaConfigurationError(RuntimeError):
    """Raised when media provider settings are missing or invalid."""


def _model_for(kind: str) -> str:
    if kind not in {"image", "video"}:
        raise ValueError("kind must be 'image' or 'video'")
    model = os.getenv("IMAGE_MODEL" if kind == "image" else "VIDEO_MODEL", "").strip()
    if not MODEL_PATTERN.fullmatch(model):
        raise MediaConfigurationError(
            f"Set {'IMAGE_MODEL' if kind == 'image' else 'VIDEO_MODEL'} as a Replicate model in owner/name format."
        )
    return model


def _headers() -> dict[str, str]:
    token = os.getenv("REPLICATE_API_TOKEN", "").strip()
    if not token:
        raise MediaConfigurationError("Set REPLICATE_API_TOKEN in the server environment.")
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "wait=60",
    }


def _decode_options(options: dict[str, Any] | str | None) -> dict[str, Any]:
    if options is None or options == "":
        return {}
    if isinstance(options, str):
        try:
            options = json.loads(options)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Advanced settings must be valid JSON: {exc.msg}") from exc
    if not isinstance(options, dict):
        raise ValueError("Advanced settings must be a JSON object.")
    if len(options) > 40:
        raise ValueError("Too many model input settings.")
    return options


def generate_media(
    prompt: str,
    kind: str = "image",
    options: dict[str, Any] | str | None = None,
) -> dict[str, Any]:
    """Start a model prediction and return its status and any available outputs."""
    if not prompt or not prompt.strip():
        raise ValueError("A non-empty prompt is required.")
    model = _model_for(kind)
    model_input = _decode_options(options)
    model_input["prompt"] = prompt.strip()

    response = requests.post(
        f"{API_BASE}/models/{model}/predictions",
        headers=_headers(),
        json={"input": model_input},
        timeout=(10, 75),
    )
    if response.status_code >= 400:
        detail = response.text[:1200]
        raise RuntimeError(f"Replicate API returned HTTP {response.status_code}: {detail}")
    data = response.json()
    return {
        "provider": "Replicate",
        "model": model,
        "id": data.get("id"),
        "status": data.get("status", "unknown"),
        "output": data.get("output"),
        "error": data.get("error"),
        "prediction_url": (data.get("urls") or {}).get("web"),
        "status_api_url": (data.get("urls") or {}).get("get"),
        "note": (
            "Prediction is still running. Use the prediction URL to monitor it."
            if data.get("status") in {"starting", "processing"}
            else None
        ),
    }


def get_prediction(prediction_id: str) -> dict[str, Any]:
    """Fetch a prediction created with this server's Replicate API token."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,80}", prediction_id or ""):
        raise ValueError("Invalid prediction ID.")
    response = requests.get(
        f"{API_BASE}/predictions/{prediction_id}",
        headers=_headers(),
        timeout=(10, 30),
    )
    if response.status_code >= 400:
        raise RuntimeError(f"Replicate API returned HTTP {response.status_code}: {response.text[:1200]}")
    data = response.json()
    return {
        "id": data.get("id"),
        "status": data.get("status"),
        "output": data.get("output"),
        "error": data.get("error"),
        "prediction_url": (data.get("urls") or {}).get("web"),
    }
