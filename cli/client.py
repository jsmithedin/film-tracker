"""
Thin requests wrapper for the Film Tracker API.

All public functions raise RuntimeError on auth or API errors.
"""

import json as _json
from typing import Any

import requests

from auth import get_access_token
from config import load_config


def _request(
    method: str,
    path: str,
    body: dict | None = None,
    params: dict | None = None,
) -> Any:
    cfg = load_config()
    base = cfg.get("api_endpoint", "").rstrip("/")
    token = get_access_token()

    if not base:
        raise RuntimeError("API endpoint not configured. Run: ft configure --api-endpoint URL")
    if not token:
        raise RuntimeError("Not authenticated. Run: ft login")

    url = f"{base}{path}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    # Drop None-valued query params so they don't appear as "None" in the URL
    clean_params = {k: v for k, v in (params or {}).items() if v is not None}

    resp = requests.request(
        method,
        url,
        headers=headers,
        data=_json.dumps(body) if body is not None else None,
        params=clean_params or None,
        timeout=15,
    )

    if resp.status_code == 401:
        raise RuntimeError("Token expired or invalid. Run: ft login")
    if resp.status_code == 204:
        return None

    data = resp.json()
    if not resp.ok:
        raise RuntimeError(data.get("message") or data.get("error") or f"HTTP {resp.status_code}")
    return data


def get(path: str, params: dict | None = None) -> Any:
    return _request("GET", path, params=params)


def post(path: str, body: dict) -> Any:
    return _request("POST", path, body=body)


def put(path: str, body: dict) -> Any:
    return _request("PUT", path, body=body)


def delete(path: str) -> None:
    _request("DELETE", path)
