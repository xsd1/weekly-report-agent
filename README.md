## Weekly Report Agent（第一版）

一个最小可用的「智能周报 Agent」示例，可以：

- 读取配置（`config.yaml` 或 `config.example.yaml`）；
- 从本地 Git 仓库采集最近 N 天的提交记录（简化版数据源）；
- 调用大语言模型（默认 OpenAI GPT-4.1-mini）生成中文周报；
- 按配置将周报发送到飞书/钉钉机器人（可选）。

---

### 1. 环境准备

```bash
pip install -r requirements.txt
```

设置环境变量（以 Windows cmd 为例）：

```cmd
set OPENAI_API_KEY=你的key
```

（如使用兼容的其他 LLM 服务，可在 `config.yaml` 中配置 `base_url` 和 `model`。）

---

### 2. 配置文件

复制示例配置为正式配置：

```bash
copy config.example.yaml config.yaml
```

根据需要修改：

- `general.days_back`：统计天数范围；
- `sources.git.repo_path`：需要统计的 Git 仓库路径；
- `notifications.feishu/dingtalk`：
  - `enabled`: 是否启用；
  - `webhook_url`: 填入对应机器人的 Webhook 地址。

---

### 3. 运行方式

在项目根目录执行：

```bash
python main.py
```

脚本会：

- 从 Git 中拉取最近 N 天的提交；
- 调用 LLM 生成一份周报文本；
- 在终端输出周报；
- 如已配置 Webhook 且 enabled=true，会同步发送到飞书/钉钉。

---

### 4. 下一步可以扩展的方向

- 将 `tasks.py` / `web_search.py` 中的 stub 替换为真实的 Jira、飞书多维表格、Web 搜索实现；
- 增加个人周报、生成功能多模版支持；
- 引入定时任务或 CI 定时触发，实现真正的「每周自动跑一次」；
- 增强错误处理、日志与告警能力。


