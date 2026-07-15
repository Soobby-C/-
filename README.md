# 数智瞭望系统

面向数据采集、智能分析与团队协作的一体化全栈平台。

系统由用户端、管理端和 FastAPI 后端组成，覆盖数据采集、数据仓库、智能问数、AI 模型管理、数字员工、即时通信、内容审核以及 RBAC 权限管理等场景。

## 功能概览

### 用户端

- 用户注册、登录与个人资料管理
- 私聊、群聊、好友管理和聊天记录搜索
- 群公告、群文件与文件发送
- 浏览并调用已启用的 AI 模型
- 选择数字员工进行流式对话

### 管理端

- 用户、角色和权限管理（RBAC）
- 数据源配置、采集任务与深度采集
- 数据仓库与采集结果管理
- AI 模型配置、连接测试和默认模型切换
- 数字员工及技能管理
- 自然语言智能问数
- 聊天内容与采集内容审核
- 群组、群文件和可视化大屏管理

## 系统架构

```mermaid
flowchart LR
    U["普通用户"] --> UF["用户端 Vue 3"]
    A["管理员"] --> AF["管理端 Vue 3"]
    UF --> API["FastAPI 后端"]
    AF --> API
    API --> DB[("MySQL")]
    API --> AI["AI 模型接口"]
    API --> CRAWL["Crawl4AI 数据采集"]
```

## 技术栈

| 模块 | 主要技术 |
| --- | --- |
| 用户端 | Vue 3、Vue Router、Pinia、Vite、Tailwind CSS |
| 管理端 | Vue 3、Vue Router、Pinia、Vite、Tailwind CSS、ECharts、ECharts GL |
| 后端 | Python、FastAPI、SQLAlchemy、Pydantic、JWT |
| 数据库 | MySQL 8.x、PyMySQL |
| 数据采集 | Crawl4AI |
| AI 接入 | HTTPX、OpenAI 兼容接口 |

## 项目结构

```text
Digitala_Observation_System/
└── project/
    ├── user_frontend/       # 用户端，默认端口 5177
    ├── admin_frontend/      # 管理端，默认端口 5174
    ├── backend/             # FastAPI 后端，默认端口 8001
    │   ├── controller/      # API 路由与请求处理
    │   ├── core/            # 配置、数据库、安全与内容审核
    │   ├── dao/             # 数据访问层
    │   ├── models/          # SQLAlchemy 数据模型
    │   ├── schemas/         # Pydantic 数据结构
    │   ├── service/         # 数据采集与分析服务
    │   ├── main.py          # 后端入口
    │   ├── init_db.py       # 默认管理员初始化
    │   └── init_rbac.py     # RBAC 初始数据
    ├── admin_design/        # 管理端设计稿
    └── use_design/          # 用户端设计稿
```

## 环境要求

- Python 3.10+
- Node.js 18+
- npm 9+
- MySQL 8.x

## 快速开始

### 1. 获取项目

```bash
git clone https://github.com/Soobby-C/-.git
cd -/Digitala_Observation_System/project
```

> 仓库名目前为 `-`。如果你已重命名仓库，请将命令中的目录名替换为新名称。

### 2. 创建数据库

登录 MySQL 后执行：

```sql
CREATE DATABASE data_analysis
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

### 3. 配置并启动后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install httpx crawl4ai
Copy-Item .env.example .env
```

Linux 或 macOS：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install httpx crawl4ai
cp .env.example .env
```

编辑 `.env`，填写数据库连接信息和安全密钥：

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=data_analysis

SECRET_KEY=replace_with_a_long_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

创建数据表并初始化管理员与 RBAC 数据：

```bash
python -c "import main; from init_db import init_db; init_db()"
python init_rbac.py
```

启动后端：

```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

后端服务地址：

- API：<http://localhost:8001>
- 健康检查：<http://localhost:8001/health>
- Swagger：<http://localhost:8001/docs>
- ReDoc：<http://localhost:8001/redoc>

如需使用网页采集功能，请在虚拟环境中额外执行：

```bash
crawl4ai-setup
```

### 4. 启动用户端

打开新终端，在 `project` 目录执行：

```bash
cd user_frontend
npm ci
npm run dev
```

访问 <http://localhost:5177>。

### 5. 启动管理端

再打开一个终端，在 `project` 目录执行：

```bash
cd admin_frontend
npm ci
npm run dev
```

访问 <http://localhost:5174>。

初始化脚本创建的默认管理员为：

```text
用户名：admin
密码：admin123
```

首次登录后请立即修改默认密码。

## AI 模型配置

项目不内置可直接调用的模型密钥。启动系统后，使用管理员账号进入“模型管理”，填写模型名称、接口地址、模型标识和 API Key，并执行连接测试。

模型接口应兼容常见的 OpenAI Chat Completions 请求格式。请勿把真实 API Key 提交到代码仓库。

## 构建与检查

构建用户端：

```bash
cd user_frontend
npm run build
```

构建管理端：

```bash
cd admin_frontend
npm run build
```

检查后端 Python 语法：

```bash
python -m compileall -q backend
```

## 常见问题

### 前端无法连接后端

确认后端运行在 `8001` 端口。当前前端源码默认访问 `http://localhost:8001`。

### 后端提示数据库连接失败

确认 MySQL 服务已启动、`data_analysis` 数据库已创建，并检查 `backend/.env` 中的主机、端口、用户名和密码。

### 缺少 `httpx` 或 `crawl4ai`

```bash
pip install httpx crawl4ai
```

### 采集任务无法启动浏览器

```bash
crawl4ai-setup
```

## 部署提示

当前项目默认面向本地开发环境。部署到服务器前请：

- 将前端 API 地址改为实际后端地址
- 调整后端 CORS 白名单
- 更换 JWT 密钥和默认管理员密码
- 使用环境变量管理数据库密码与模型密钥
- 启用 HTTPS，并限制数据库和后端服务的公网访问

## 安全说明

- `.env`、数据库导出、上传文件、缓存、日志和构建产物已通过 `.gitignore` 排除
- 请勿提交真实数据库密码、JWT 密钥或 AI API Key
- 如果凭据曾被提交或公开，请立即轮换；仅从最新代码中删除并不能使旧凭据失效
