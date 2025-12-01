from __future__ import annotations

import os
from typing import List

from openai import OpenAI

from .config import AppConfig
from .models import WeeklyContext, WorkItem


def _build_system_prompt(cfg: AppConfig) -> str:
    if cfg.general.language == "zh":
        return (
            "你是一名负责团队周报的智能助理。"
            "根据输入的结构化工作项数据，总结出本周团队周报，"
            "要求：用中文，结构清晰，包含整体进展、主要项目进展、问题与风险、下周计划四个部分，"
            "不要捏造不存在的项目或数据。"
        )
    return (
        "You are an AI assistant generating weekly team status reports based on structured work items. "
        "Produce a clear, concise report including: overall summary, key project updates, risks/issues, and next plans. "
        "Do not fabricate projects or data that are not present in the input."
    )


def _format_items_for_llm(items: List[WorkItem]) -> str:
    lines: List[str] = []
    for it in items:
        date_str = it.date.isoformat() if it.date else ""
        line = (
            f"- id: {it.id}, type: {it.type}, project: {it.project}, owner: {it.owner}, "
            f"date: {date_str}\n"
            f"  title: {it.title}\n"
            f"  summary: {it.summary}\n"
            f"  source: {it.source}, impact: {it.impact_level}"
        )
        lines.append(line)
    return "\n".join(lines)


def generate_weekly_report(cfg: AppConfig, ctx: WeeklyContext) -> str:
    """
    调用 LLM，将结构化 WeeklyContext 转换为人类可读的周报文本。
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in environment.")

    client = OpenAI(
        api_key=api_key,
        base_url=cfg.llm.base_url or None,
    )

    system_prompt = _build_system_prompt(cfg)
    items_text = _format_items_for_llm(ctx.items)
    notes_text = "\n".join(f"- {n}" for n in ctx.notes)

    user_prompt = (
        f"时间范围：{ctx.start_date.date()} ~ {ctx.end_date.date()}\n"
        f"以下是本期收集到的结构化工作项数据：\n"
        f"{items_text}\n\n"
        f"补充备注（可能为空）：\n{notes_text}\n\n"
        "请基于上述信息生成一份团队周报。"
    )

    response = client.chat.completions.create(
        model=cfg.llm.model,
        temperature=cfg.llm.temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    content = response.choices[0].message.content or ""
    return content.strip()


