from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

import yaml


@dataclass
class LLMConfig:
    provider: str
    model: str
    base_url: str = ""
    temperature: float = 0.3


@dataclass
class FeishuConfig:
    enabled: bool = False
    webhook_url: str = ""


@dataclass
class DingtalkConfig:
    enabled: bool = False
    webhook_url: str = ""


@dataclass
class NotificationsConfig:
    feishu: FeishuConfig
    dingtalk: DingtalkConfig


@dataclass
class GitSourceConfig:
    enabled: bool = True
    repo_path: str = "."


@dataclass
class TaskSourceConfig:
    enabled: bool = False
    provider: str = "jira"


@dataclass
class WebSearchSourceConfig:
    enabled: bool = False
    provider: str = "bing"
    api_key_env: str = "BING_API_KEY"


@dataclass
class SourcesConfig:
    git: GitSourceConfig
    tasks: TaskSourceConfig
    web_search: WebSearchSourceConfig


@dataclass
class GeneralConfig:
    days_back: int = 7
    language: str = "zh"


@dataclass
class AppConfig:
    general: GeneralConfig
    llm: LLMConfig
    notifications: NotificationsConfig
    sources: SourcesConfig


def _load_yaml(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_config(path: str = "config.yaml") -> AppConfig:
    """
    加载应用配置；如不存在 config.yaml，则回退到 config.example.yaml。
    """
    if not os.path.exists(path):
        example_path = "config.example.yaml"
        if not os.path.exists(example_path):
            raise FileNotFoundError(
                f"Config file '{path}' not found and example config '{example_path}' is missing."
            )
        data = _load_yaml(example_path)
    else:
        data = _load_yaml(path)

    general_data = data.get("general", {}) or {}
    llm_data = data.get("llm", {}) or {}
    notif_data = data.get("notifications", {}) or {}
    sources_data = data.get("sources", {}) or {}

    general = GeneralConfig(**general_data)
    llm = LLMConfig(**llm_data)

    feishu_cfg = FeishuConfig(**(notif_data.get("feishu") or {}))
    dingtalk_cfg = DingtalkConfig(**(notif_data.get("dingtalk") or {}))
    notifications = NotificationsConfig(feishu=feishu_cfg, dingtalk=dingtalk_cfg)

    git_src = GitSourceConfig(**(sources_data.get("git") or {}))
    task_src = TaskSourceConfig(**(sources_data.get("tasks") or {}))
    web_src = WebSearchSourceConfig(**(sources_data.get("web_search") or {}))
    sources = SourcesConfig(git=git_src, tasks=task_src, web_search=web_src)

    return AppConfig(
        general=general,
        llm=llm,
        notifications=notifications,
        sources=sources,
    )


def get_env(name: str, default: Optional[str] = None, required: bool = False) -> str:
    value = os.getenv(name, default)
    if required and not value:
        raise RuntimeError(f"Required environment variable '{name}' is not set.")
    return value or ""


