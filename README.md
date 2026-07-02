# Smart Dining Agent

一个基于 FastAPI、LangChain/LangGraph、MySQL 和 Milvus 的智能点餐助手 Demo。用户可以通过网页聊天窗口查询菜单、按口味推荐菜品，并创建到店预约。

## 界面预览

首页界面：

![首页界面](docs/images/home.png)

智能对话与预约演示：

![智能对话演示](docs/images/chat-demo.png)

## 功能亮点

- 智能对话：使用 DeepSeek Chat 作为对话模型，负责理解用户需求并调用工具。
- 菜品查询：从 MySQL 读取菜单数据，支持展示菜名、价格、分类、口味和辣度。
- 语义推荐：使用 DashScope Embedding 将菜品向量化，存入 Milvus，根据用户口味偏好做相似度检索。
- 预约下单：收集人数、到店时间、座位偏好、主菜偏好和备注后写入 MySQL。
- 地图工具：集成高德地图 API，可扩展路线规划、地址解析、周边搜索等能力。
- 前后端一体：FastAPI 同时提供接口和静态页面托管，访问一个地址即可体验。

## 技术栈

- Backend: FastAPI, Uvicorn, SQLAlchemy
- Agent: LangChain, LangGraph
- LLM: DeepSeek Chat
- Embedding: DashScope text-embedding-v3
- Database: MySQL 8.0
- Vector Database: Milvus
- Frontend: HTML, CSS, JavaScript
- Deployment: Docker, Docker Compose

## 项目结构

```text
smart-dining-agent/
├── app/
│   ├── api/                  # FastAPI 入口和路由
│   ├── clients/              # MySQL、Milvus、LLM 客户端
│   ├── core/                 # 配置和生命周期管理
│   ├── services/             # Agent 流式对话服务
│   ├── tools/                # Agent 工具：菜单、推荐、预约、高德地图
│   └── sync_data_to_milvus.py
├── database/
│   └── init.sql              # MySQL 表结构和菜单演示数据
├── frontend/
│   └── index.html            # 聊天页面
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## 快速运行

### 1. 准备配置

复制环境变量模板：

```bash
cp .env.example .env
```

然后填写自己的 API Key：

```text
DEEPSEEK_API_KEY=你的 DeepSeek Key
DASHSCOPE_API_KEY=你的 DashScope Key
GAODE_API_KEY=你的高德 Key
```

如果只想体验菜单查询和预约，仍然建议保留有效的 DeepSeek Key；语义推荐需要 DashScope Key 和 Milvus 向量数据。

### 2. 启动基础服务

```bash
docker compose up -d mysql etcd minio milvus-standalone
```

MySQL 会自动执行 `database/init.sql`，创建表并导入菜单演示数据。

### 3. 同步菜品向量到 Milvus

```bash
docker compose run --rm sync
```

这一步会读取 MySQL 菜单数据，调用 DashScope Embedding 生成向量，并写入 Milvus。

### 4. 启动应用

```bash
docker compose up -d app
```

浏览器访问：

```text
http://localhost:8300
```

健康检查：

```text
http://localhost:8300/health
```

## 常用测试问题

```text
菜单里有什么菜？
我想吃辣一点的菜，帮我推荐几个。
我想预约明天晚上 7 点，两个人，靠窗。
餐厅在哪里？
```

## 本地 Python 运行

如果不使用 Docker，需要本机提前启动 MySQL 和 Milvus，并在 `.env` 中配置连接信息。

```bash
pip install -r requirements.txt
python app/sync_data_to_milvus.py
uvicorn app.api.main:app --host 0.0.0.0 --port 8300
```

## 发布说明

- `.env` 包含私密 API Key，不应提交到 GitHub。
- `.env.example` 是可公开的配置模板。
- `database/init.sql` 只包含演示菜单数据和必要表结构。
- 前端接口使用相对路径 `/chat`，本地、Docker 和云服务器部署都不需要改前端代码。

## 后续优化方向

- 增加用户登录和订单管理页面。
- 增加预约取消、修改和查询能力。
- 对 Agent 工具调用结果增加结构化校验。
- 增加自动化测试和 CI。
- 部署到云服务器，README 顶部增加在线 Demo 链接。
