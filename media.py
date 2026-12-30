"""Thin media-provider adapter; configure a compatible provider explicitly."""
from __future__ import annotations
import os
import requests

def generate_media(prompt: str, kind: str = "image") -> dict:
    base = os.getenv("MEDIA_API_BASE_URL", "").rstrip("/")
    key = os.getenv("MEDIA_API_KEY", "")
    model = os.getenv("IMAGE_MODEL" if kind == "image" else "VIDEO_MODEL", "")
    if not base or not key or not model:
        raise RuntimeError("Media provider is not configured. Set MEDIA_API_BASE_URL, MEDIA_API_KEY and the requested model.")
    # Provider APIs differ. This adapter uses a documented, generic JSON contract;
    # adapt the endpoint/payload to the provider selected by the project owner.
    response = requests.post(
        f"{base}/generations",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={"model": model, "prompt": prompt, "type": kind},
        timeout=90,
    )
    response.raise_for_status()
    return response.json()
