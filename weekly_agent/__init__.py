"""
Weekly Report Agent package.

First version: minimal end-to-end flow
- 读取配置
- 从本地 Git 仓库采集最近若干天的提交信息（简化版）
- 构造结构化周报数据
- 调用 LLM 生成周报文本
- 通过飞书/钉钉 Webhook 发送
"""


