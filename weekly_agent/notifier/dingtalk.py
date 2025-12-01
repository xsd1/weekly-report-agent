from __future__ import annotations

import json
from typing import Optional

import requests

from ..config import DingtalkConfig


def send_dingtalk_text(cfg: DingtalkConfig, title: str, content: str) -> Optional[requests.Response]:
    if not cfg.enabled:
        return None
    if not cfg.webhook_url:
        raise RuntimeError("Dingtalk webhook_url is not configured.")

    text = f"{title}\n\n{content}"
    payload = {
        "msgtype": "text",
        "text": {
            "content": text,
        },
    }
    resp = requests.post(cfg.webhook_url, data=json.dumps(payload), headers={"Content-Type": "application/json"})
    resp.raise_for_status()
    return resp


