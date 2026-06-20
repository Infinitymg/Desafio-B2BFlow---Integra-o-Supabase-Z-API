from __future__ import annotations

import logging
from dataclasses import dataclass

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ZapiSendResult:
    ok: bool
    status_code: int
    raw: dict | str | None


class ZapiClient:
    """Cliente para enviar mensagens via Z-API."""

    def __init__(self, instance: str, token: str, timeout_seconds: int = 30):
        self._instance = instance.rstrip("/")

        if not self._instance.startswith(("https://", "http://")):
            raise ValueError("ZAPI_INSTANCE must be a valid URL")

        self._token = token
        self._timeout_seconds = timeout_seconds

    @retry(
        wait=wait_exponential(multiplier=1, min=1, max=10),
        stop=stop_after_attempt(3),
    )
    def send_text(self, to_phone: str, text: str) -> ZapiSendResult:
        url = f"{self._instance}/message/send"
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }
        payload = {"to": to_phone, "message": text}

        r = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=self._timeout_seconds,
        )

        try:
            raw: dict | str | None = r.json()
        except Exception:
            raw = r.text

        ok = 200 <= r.status_code < 300
        if not ok:
            logger.warning(
                "Z-API send failed",
                extra={
                    "status_code": r.status_code,
                    "to": to_phone,
                    "raw": raw,
                },
            )

        return ZapiSendResult(ok=ok, status_code=r.status_code, raw=raw)
