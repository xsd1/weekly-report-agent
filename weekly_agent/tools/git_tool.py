from langchain.tools import BaseTool
from typing import List
from datetime import datetime, timedelta
import subprocess


class GitTool(BaseTool):
    name = "GitTool"
    description = "从 Git 仓库中获取最近的提交记录"

    def _run(self, repo_path: str, days_back: int) -> List[dict]:
        since_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        log_format = "%H|%an|%ad|%s"
        output = subprocess.run(
            ["git", "log", f'--since="{since_date}"', f"--pretty=format:{log_format}", "--date=iso"],
            cwd=repo_path,
            check=True,
            capture_output=True,
            text=True,
        ).stdout

        items = []
        for line in output.splitlines():
            parts = line.split("|", maxsplit=3)
            if len(parts) != 4:
                continue
            commit_hash, author, date_str, subject = parts
            dt = datetime.fromisoformat(date_str.strip())
            items.append(
                {
                    "id": commit_hash,
                    "title": subject.strip(),
                    "summary": f"提交人：{author}",
                    "type": "code",
                    "project": "default",
                    "owner": author,
                    "date": dt.isoformat(),
                    "source": "git",
                }
            )
        return items