"""Small typed client for the email template endpoints used by the example."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: object, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


@dataclass(frozen=True)
class Template:
    template_id: str
    name: str


class InfraiEmail:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = "https://api.infrai.cc"

    def _request(self, method: str, path: str, payload: dict[str, object]) -> dict[str, object]:
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        for attempt in range(4):
            try:
                with urlopen(request, timeout=20) as response:
                    status = response.status
                    raw = response.read()
                    headers = response.headers
            except HTTPError as error:
                status = error.code
                raw = error.read()
                headers = error.headers
            except URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                code = str(error.get("code", "REQUEST_REJECTED"))
                if status == 429 and attempt < 3:
                    retry_after = headers.get("Retry-After")
                    delay = int(retry_after) if retry_after and retry_after.isdigit() else 2**attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(code, error, status)
            return envelope
        raise RuntimeError("request retry limit reached")

    def create_template(self, name: str, subject: str, html: str) -> Template:
        envelope = self._request("POST", "/v1/email/template/create", {
            "name": name,
            "subject": subject,
            "html": html,
        })
        data = envelope.get("data") or {}
        return Template(str(data["template_id"]), name)

    def preview_template(self, template_id: str, template_vars: dict[str, str]) -> str:
        envelope = self._request("POST", f"/v1/email/template/preview/{template_id}", {
            "vars": template_vars,
        })
        data = envelope.get("data") or {}
        return str(data["rendered_html"])
