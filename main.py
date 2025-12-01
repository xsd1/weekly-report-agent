from __future__ import annotations

from datetime import datetime, timedelta

from weekly_agent.config import AppConfig, load_config
from weekly_agent.llm_client import generate_weekly_report
from weekly_agent.models import WeeklyContext
from weekly_agent.notifier.dingtalk import send_dingtalk_text
from weekly_agent.notifier.feishu import send_feishu_text
from weekly_agent.tools.git import collect_git_commits
from weekly_agent.tools.task_tool import collect_tasks_stub
from weekly_agent.tools.web_search import collect_web_research_stub


def build_weekly_context(cfg: AppConfig) -> WeeklyContext:
    end = datetime.now()
    start = end - timedelta(days=cfg.general.days_back)
    ctx = WeeklyContext(start_date=start, end_date=end)

    # Git
    if cfg.sources.git.enabled:
        git_items = collect_git_commits(cfg.sources.git.repo_path, cfg.general.days_back)
        ctx.items.extend(git_items)

    # Tasks (stub)
    if cfg.sources.tasks.enabled:
        task_items = collect_tasks_stub()
        ctx.items.extend(task_items)

    # Web research (stub)
    if cfg.sources.web_search.enabled:
        web_items = collect_web_research_stub()
        ctx.items.extend(web_items)

    return ctx


def main() -> None:
    cfg = load_config()
    ctx = build_weekly_context(cfg)

    if not ctx.items:
        ctx.notes.append("本期未收集到任何工作项数据，可能是数据源未配置或暂无更新。")

    report = generate_weekly_report(cfg, ctx)
    title = f"自动生成周报（{ctx.start_date.date()} ~ {ctx.end_date.date()}）"

    # 输出到控制台，便于本地查看
    print("=" * 80)
    print(title)
    print("=" * 80)
    print(report)

    # 发送到飞书 / 钉钉（按配置启用）
    send_feishu_text(cfg.notifications.feishu, title, report)
    send_dingtalk_text(cfg.notifications.dingtalk, title, report)


if __name__ == "__main__":
    main()


