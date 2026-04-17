"""
Session 10 — Webhook Signature Validation
Agent Factory Course | BDNHOST Academy

Never trust incoming webhooks without verifying the signature.
This module handles HMAC-SHA256 validation for common providers.
"""

import hashlib
import hmac
import time


def validate_webhook_signature(
    payload: bytes,
    signature: str,
    secret: str,
    max_age_seconds: int = 300,
    timestamp: int | None = None,
) -> bool:
    """
    Validate HMAC-SHA256 webhook signature.

    Args:
        payload: Raw request body (bytes)
        signature: Signature from header (hex string)
        secret: Shared secret key
        max_age_seconds: Reject webhooks older than this (replay protection)
        timestamp: Unix timestamp from webhook (optional)

    Returns:
        True if signature is valid and not expired
    """
    # Replay protection
    if timestamp is not None:
        age = abs(time.time() - timestamp)
        if age > max_age_seconds:
            return False

    # Compute expected signature
    expected = hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()

    # Constant-time comparison (prevents timing attacks)
    return hmac.compare_digest(expected, signature)


# Usage example with FastAPI
"""
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()

@app.post("/webhook")
async def handle_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Signature-256", "")
    timestamp = int(request.headers.get("X-Timestamp", "0"))

    if not validate_webhook_signature(body, signature, WEBHOOK_SECRET, timestamp=timestamp):
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Safe to process
    data = await request.json()
    ...
"""
