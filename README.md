# Smart Appointment AI Agent

Smart Appointment AI Agent 是一个面向按摩门店预约与咨询场景的智能前台系统。项目基于 FastAPI、LangChain、FAISS、SQLite 和多 Agent 协作架构，覆盖意图识别、RAG 知识问答、技师匹配、预约管理、用户行为分析和个性化提醒等能力。

## 核心能力

- 智能任务分类：识别用户是在咨询服务、发起预约、查询支付/统计，还是提出无关问题。
- 多 Agent 协作：由任务分类 Agent、咨询 Agent、预约 Agent、用户行为 Agent 分工处理复杂流程。
- RAG 知识咨询：使用知识库检索结合大模型生成自然语言回答。
- 智能预约管理：根据时间、服务项目、技师偏好和可用性完成预约信息收集与确认。
- 用户行为分析：记录用户咨询、预约、偏好和反馈，用于后续推荐与回访提醒。
- 可切换模型提供商：支持 Azure OpenAI、OpenAI 兼容接口、Qwen、DeepSeek、Zhipu 等配置方式。

## 技术栈

- 后端：FastAPI、Uvicorn
- AI 框架：LangChain
- 向量检索：FAISS
- 数据库：SQLite、SQLAlchemy
- 前端页面：Jinja2、CSS
- 配置管理：python-dotenv
- 测试：pytest、pytest-asyncio

## 项目结构

```text
.
├── agents/                 # Agent 编排与各业务 Agent
│   ├── appointment/         # 预约解析、技师匹配、消息构建
│   ├── consultant/          # 知识检索、提示词构建、回答生成
│   ├── task_classification/ # 意图分类、状态管理、路由
│   └── user_behavior/       # 行为记录、偏好管理、模式分析
├── api/                     # FastAPI 接口层
├── config/                  # 配置、数据库、模型 Provider
├── db/                      # SQLAlchemy 模型与 Repository
├── services/                # 业务服务层
├── tests/                   # 自动化测试
├── web/                     # 页面路由、模板、静态资源
├── app.py                   # 应用入口
├── requirements.txt         # Python 依赖
└── .env.example             # 环境变量模板
```

## 快速开始

创建并激活虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

安装依赖：

```powershell
pip install -r requirements.txt
```

复制环境变量模板：

```powershell
Copy-Item .env.example .env
```

在 `.env` 中填写模型和 Embedding 配置。默认示例使用 OpenAI 兼容格式：

```env
MODEL_PROVIDER=qwen
LLM_API_KEY=your_llm_api_key_here
LLM_BASE_URL=your_openai_compatible_chat_base_url_here
LLM_MODEL=your_chat_model_name_here

EMBEDDING_PROVIDER=qwen
EMBEDDING_API_KEY=your_embedding_api_key_here
EMBEDDING_BASE_URL=your_openai_compatible_embedding_base_url_here
EMBEDDING_MODEL=your_embedding_model_name_here
```

启动服务：

```powershell
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

访问：

- Web 页面：http://127.0.0.1:8000
- API 文档：http://127.0.0.1:8000/docs
- ReDoc：http://127.0.0.1:8000/redoc

## 测试

```powershell
pytest
```

## 设计约束

项目按 Web/API、Agents、Services、DB 分层组织。下层模块不反向调用上层模块，Agent 负责智能流程编排，Service 负责业务逻辑，Repository 负责数据访问，降低循环依赖和后续维护成本。

## 项目定位

这是一个围绕真实门店前台工作流设计的个人项目，重点展示 AI Agent 在预约调度、服务咨询、用户偏好沉淀和业务流程自动化中的落地方式。当前版本保留了清晰的分层结构和可扩展接口，后续可继续补充鉴权、权限隔离、日志监控、部署配置、数据备份和更完整的异常处理。
