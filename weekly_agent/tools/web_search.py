from __future__ import annotations

from typing import List
from datetime import datetime
from ..models import WorkItem
import requests
import os


def collect_web_research(query: str, max_results: int = 5) -> List[WorkItem]:
    """
    使用 Bing Search API 从 Web 搜索中收集调研信息。

    Args:
        query (str): 搜索关键词。
        max_results (int): 返回的最大结果数。

    Returns:
        List[WorkItem]: 搜索结果转换为 WorkItem 列表。
    """
    # 从环境变量中获取 Bing Search API Key
    api_key = os.getenv("BING_SEARCH_API_KEY")
    if not api_key:
        raise ValueError("请在环境变量中设置 BING_SEARCH_API_KEY")

    # Bing Search API 的 URL 和参数
    endpoint = "https://api.bing.microsoft.com/v7.0/search"
    headers = {"Ocp-Apim-Subscription-Key": api_key}
    params = {"q": query, "count": max_results, "textDecorations": True, "textFormat": "HTML"}

    # 发起请求
    response = requests.get(endpoint, headers=headers, params=params)
    if response.status_code != 200:
        raise RuntimeError(f"搜索 API 请求失败，状态码: {response.status_code}, 响应: {response.text}")

    # 解析搜索结果
    search_results = response.json().get("webPages", {}).get("value", [])
    work_items = [
        WorkItem(
            id=f"web-{i + 1}",
            title=result["name"],
            summary=result["snippet"],
            type="research",
            project="web_research",
            owner="web_search_tool",
            date=datetime.now(),
            source="web",
        )
        for i, result in enumerate(search_results)
    ]

    return work_items


if __name__ == "__main__":
    # 示例：从环境变量中读取 API Key
    os.environ["BING_SEARCH_API_KEY"] = "your_bing_search_api_key_here"

    # 调用搜索函数
    results = collect_web_research(query="LangChain examples", max_results=3)
    for item in results:
        print(f"{item.title} - {item.summary}")


