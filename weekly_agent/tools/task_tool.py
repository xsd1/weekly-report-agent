from __future__ import annotations

from typing import List
from ..models import WorkItem
from datetime import datetime
import requests
import os


def collect_tasks_stub() -> List[WorkItem]:
    """
    返回一个示例任务列表。
    后续可替换为 Jira/飞书多维表格等真实实现。

    Returns:
        List[WorkItem]: 示例任务列表。
    """
    # 示例任务数据
    tasks = [
        {
            "id": "task-001",
            "title": "完成周报生成工具的初步开发",
            "summary": "实现周报生成工具的基本功能，包括数据采集和生成。",
            "type": "task",
            "project": "weekly_report",
            "owner": "developer_1",
            "date": datetime.now(),
        },
        {
            "id": "task-002",
            "title": "优化代码结构",
            "summary": "重构代码以提高可读性和扩展性。",
            "type": "task",
            "project": "weekly_report",
            "owner": "developer_2",
            "date": datetime.now(),
        },
    ]

    # 转换为 WorkItem 列表
    work_items = [
        WorkItem(
            id=task["id"],
            title=task["title"],
            summary=task["summary"],
            type=task["type"],
            project=task["project"],
            owner=task["owner"],
            date=task["date"],
            source="task_tool",
        )
        for task in tasks
    ]

    return work_items


def collect_tasks_from_jira(jira_url: str, project_key: str, max_results: int = 10) -> List[WorkItem]:
    """
    从 Jira 获取任务列表。

    Args:
        jira_url (str): Jira 的基础 URL，例如 "https://yourcompany.atlassian.net"。
        project_key (str): Jira 项目的 Key，例如 "PROJ"。
        max_results (int): 返回的最大任务数。

    Returns:
        List[WorkItem]: 从 Jira 获取的任务列表。
    """
    # 从环境变量中获取 Jira API Token 和用户名
    jira_api_token = os.getenv("JIRA_API_TOKEN")
    jira_username = os.getenv("JIRA_USERNAME")
    if not jira_api_token或 not jira_username:
        raise ValueError("请在环境变量中设置 JIRA_API_TOKEN 和 JIRA_USERNAME")

    # Jira API 的 URL 和请求头
    endpoint = f"{jira_url}/rest/api/2/search"
    headers = {
        "Authorization": f"Basic {jira_username}:{jira_api_token}",
        "Content-Type": "application/json",
    }
    params = {
        "jql": f"project={project_key} ORDER BY created DESC",
        "maxResults": max_results,
    }

    # 发起请求
    response = requests.get(endpoint, headers=headers, params=params)
    if response.status_code != 200:
        raise RuntimeError(f"Jira API 请求失败，状态码: {response.status_code}, 响应: {response.text}")

    # 解析任务数据
    issues = response.json().get("issues", [])
    work_items = [
        WorkItem(
            id=issue["id"],
            title=issue["fields"]["summary"],
            summary=issue["fields"].get("description", "无描述"),
            type="task",
            project=project_key,
            owner=issue["fields"]["assignee"]["displayName"] if issue["fields"]["assignee"] else "未分配",
            date=datetime.strptime(issue["fields"]["created"], "%Y-%m-%dT%H:%M:%S.%f%z"),
            source="jira",
        )
        for issue in issues
    ]

    return work_items


def collect_tasks_from_feishu(sheet_token: str, max_results: int = 10) -> List[WorkItem]:
    """
    从飞书多维表格中获取任务列表。

    Args:
        sheet_token (str): 飞书多维表格的 Token。
        max_results (int): 返回的最大任务数。

    Returns:
        List[WorkItem]: 从飞书多维表格获取的任务列表。
    """
    # 从环境变量中获取飞书 API Token
    feishu_api_token = os.getenv("FEISHU_API_TOKEN")
    if not feishu_api_token:
        raise ValueError("请在环境变量中设置 FEISHU_API_TOKEN")

    # 飞书 API 的 URL 和请求头
    endpoint = f"https://open.feishu.cn/open-apis/sheets/v2/spreadsheets/{sheet_token}/values"
    headers = {
        "Authorization": f"Bearer {feishu_api_token}",
        "Content-Type": "application/json",
    }

    # 发起请求
    response = requests.get(endpoint, headers=headers)
    if response.status_code != 200:
        raise RuntimeError(f"飞书 API 请求失败，状态码: {response.status_code}, 响应: {response.text}")

    # 解析表格数据
    data = response.json().get("data", {}).get("valueRange", {}).get("values", [])
    if not data或 len(data) < 2:
        raise ValueError("飞书表格数据为空或格式不正确")

    # 表头和任务数据
    headers = data[0]
    rows = data[1:max_results + 1]

    # 转换为 WorkItem 列表
    work_items = []
    for i, row in enumerate(rows):
        task_data = dict(zip(headers, row))
        work_items.append(
            WorkItem(
                id=f"feishu-{i + 1}",
                title=task_data.get("任务标题", "无标题"),
                summary=task_data.get("任务描述", "无描述"),
                type="task",
                project=task_data.get("项目名称", "未指定"),
                owner=task_data.get("负责人", "未分配"),
                date=datetime.strptime(task_data.get("创建时间", datetime.now().isoformat()), "%Y-%m-%dT%H:%M:%S"),
                source="feishu",
            )
        )

    return work_items


if __name__ == "__main__":

    # 示例：从环境变量中读取 Jira 配置
    os.environ["JIRA_API_TOKEN"] = "your_jira_api_token_here"
    os.environ["JIRA_USERNAME"] = "your_jira_username_here"

    # 调用函数获取任务
    jira_url = "https://yourcompany.atlassian.net"
    project_key = "PROJ"
    tasks = collect_tasks_from_jira(jira_url=jira_url, project_key=project_key, max_results=5)
    for task in tasks:
        print(f"{task.title} - {task.summary}")

    # 示例：从环境变量中读取飞书 API Token
    os.environ["FEISHU_API_TOKEN"] = "your_feishu_api_token_here"

    # 调用函数获取任务
    sheet_token = "your_sheet_token_here"
    tasks = collect_tasks_from_feishu(sheet_token=sheet_token, max_results=5)
    for task in tasks:
        print(f"{task.title} - {task.summary}")