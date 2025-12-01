from __future__ import annotations

import json
from typing import Optional

import requests

from ..config import FeishuConfig


def send_feishu_text(cfg: FeishuConfig, title: str, content: str) -> Optional[requests.Response]:
    if not cfg.enabled:
        return None
    if not cfg.webhook_url:
        raise RuntimeError("Feishu webhook_url is not configured.")

    text = f"**{title}**\n\n{content}"
    payload = {
        "msg_type": "text",
        "content": {
            "text": text,
        },
    }
    resp = requests.post(cfg.webhook_url, data=json.dumps(payload), headers={"Content-Type": "application/json"})
    resp.raise_for_status()
    return resp


