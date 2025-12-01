## 周报 Agent 项目技术与框架概览

### 1. 核心语言与运行环境

- **Python / Node.js（二选一或组合）**：承担主流程编排、Tool 实现和调度脚本编写。
- **Poetry / pip / npm / pnpm**：依赖管理与环境隔离，确保多数据源工具包可控升级。
- **虚拟环境（venv）或 NVM**：在本地与服务器之间保持一致的运行时。

### 2. 调度与自动化

- **Windows 任务计划程序 / cron**：根据部署环境选择合适的定时触发方式。
- **schedule / APScheduler（Python）或 node-cron（Node.js）**：在应用内部实现更精细的任务编排与重试策略。
- **CI 平台（GitHub Actions / GitLab CI）**：可选的云端定时执行入口，便于集中日志与部署。

### 3. 数据采集工具（Tools 层）

- **Git API（GitHub / GitLab / 自建 Git 服务）**：通过 REST/GraphQL SDK 获取提交、PR/MR、Tag、Release 等数据。
- **任务系统 SDK（Jira REST API / 飞书多维表格 / Tapd 等）**：读取任务状态、负责人、截止时间等关键信息。
- **文档平台 API（飞书文档 / Confluence / Notion）**：拉取方案、会议纪要、更新记录。
- **Web 搜索 API（Bing Web Search、SerpAPI 等）**：用于外部调研、竞品跟踪。
- **HTTP/Requests/Axios**：通用的 API 调用库，封装各数据源 Tool。

### 4. 智能处理与大模型

- **LLM 服务接口**：
  - 公有云模型：OpenAI（GPT-4.x / GPT-4.1 / GPT-4.1-mini）、DeepSeek、Moonshot 等。
  - 私有化/企业版模型：供敏感数据或离线场景使用。
- **LangChain / LlamaIndex（可选）**：对 Tool 调用、Prompt 管理、数据结构化可做辅助封装；若希望保持简单，也可直接调用模型 API。
- **提示词与 Few-shot 管理**：通过配置文件或 Prompt 模版统一管理不同周报版本的提示词。

### 5. 周报模版与渲染

- **Jinja2 / Handlebars / Mustache**：将结构化数据渲染为 Markdown/富文本。
- **Markdown 处理库（markdown-it、mistune 等）**：对最终文本做格式校验与适配。
- **自定义模版仓库（YAML/JSON/Markdown）**：存放不同受众的周报模版与占位符定义。

### 6. 飞书 / 钉钉集成

- **飞书自定义机器人 Webhook**：通过签名 + HMAC 验证的方式发送 Markdown/卡片消息。
- **钉钉群机器人 Webhook**：支持 MD、ActionCard 等消息类型，需处理安全加签。
- **开放平台 SDK（可选）**：若需要交互式卡片、按钮回调、审批等高级能力，可接入官方 SDK（飞书 Open Platform / 钉钉开放平台）。
- **消息渲染适配层**：针对飞书与钉钉 Markdown 差异做统一封装，保证显示一致。

### 7. 配置与持久化

- **YAML / JSON 配置文件**：维护团队成员、项目列表、数据源参数、通知策略、模型设置等。
- **SQLite / LiteDB（可选）**：用于存放历史周报归档、执行日志、审阅记录。
- **dotenv /环境变量管理**：集中管理 API Key、Webhook、签名等敏感信息。

### 8. 日志、监控与告警

- **logging（Python）/ Winston（Node.js）**：记录采集、生成、发送各阶段的日志。
- **Sentry / OpenTelemetry（可选）**：对异常链路和性能做进一步追踪。
- **飞书/钉钉告警通道**：当任务失败或某数据源异常时，自动推送告警消息。

### 9. 安全与合规控制

- **Secrets 管理**：使用 `.env`、CI Secrets、Vault 等方式隔离凭证。
- **数据脱敏策略**：在发送到公有云 LLM 或对外频道前，剔除或替换敏感字段。
- **权限最小化**：为各平台申请最小必要权限的 API Token，降低泄露风险。

### 10. 部署与运维

- **本地脚本 + 任务计划**：适合个人/小团队先行试用。
- **云服务器 / 容器（Docker）**：将 Agent 打包为容器，定时启动或常驻运行。
- **CI/CD Pipeline**：在仓库合并后自动构建并部署到目标环境。

以上技术栈可根据团队现有基础灵活裁剪：先用 minimal 组合（如 Python + cron + Webhook）实现 MVP，再按需求逐步引入 LangChain、交互卡片、容器化等高级能力。


