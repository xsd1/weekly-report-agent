from __future__ import annotations

import subprocess
from datetime import datetime, timedelta
from typing import List

from ..models import WorkItem


def _run_git_command(args: list[str], cwd: str) -> str:
    completed = subprocess.run(
        ["git"] + args,
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"git command failed: {' '.join(args)}\nstdout: {completed.stdout}\nstderr: {completed.stderr}"
        )
    return completed.stdout


def collect_git_commits(repo_path: str, days_back: int) -> List[WorkItem]:
    """
    简化版：从本地 Git 仓库中读取最近 days_back 天的提交记录，转换为 WorkItem 列表。
    """
    since_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
    log_format = "%H|%an|%ad|%s"
    output = _run_git_command(
        ["log", f'--since="{since_date}"', f"--pretty=format:{log_format}", "--date=iso"],
        cwd=repo_path,
    )
    items: List[WorkItem] = []
    for line in output.splitlines():
        if not line.strip():
            continue
        parts = line.split("|", maxsplit=3)
        if len(parts) != 4:
            continue
        commit_hash, author, date_str, subject = parts
        try:
            dt = datetime.fromisoformat(date_str.strip())
        except ValueError:
            dt = None  # type: ignore[assignment]

        item = WorkItem(
            id=commit_hash,
            title=subject.strip() or "(no commit message)",
            summary=f"提交人：{author}",
            type="code",
            project="default",
            owner=author,
            date=dt,
            source="git",
            link=None,
            impact_level="medium",
        )
        items.append(item)
    return items


