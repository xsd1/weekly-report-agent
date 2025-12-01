from langchain.agents import initialize_agent, Tool
from langchain.agents import AgentType
from tools.git_tool import GitTool
from chains.weekly_report_chain import create_weekly_report_chain, generate_weekly_report
from datetime import datetime, timedelta
import os


def main():
    # 配置
    api_key = os.getenv("OPENAI_API_KEY")
    repo_path = "./"  # Git 仓库路径
    days_back = 7

    # 初始化工具和链
    git_tool = GitTool()
    report_chain = create_weekly_report_chain(api_key)

    # 构建上下文
    end = datetime.now()
    start = end - timedelta(days=days_back)
    context = {
        "start_date": start.strftime("%Y-%m-%d"),
        "end_date": end.strftime("%Y-%m-%d"),
        "items": git_tool.run(repo_path=repo_path, days_back=days_back),
        "notes": ["团队整体表现良好", "需要关注代码质量问题"],
    }

    # 生成周报
    report = generate_weekly_report(report_chain, context)
    print(report)


if __name__ == "__main__":
    main()