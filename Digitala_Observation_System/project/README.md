# 数智瞭望系统

数智瞭望系统是一个面向数据采集、智能分析与团队协作的全栈平台。项目由用户端、管理端和 FastAPI 后端组成，提供数据采集、数据仓库、智能问数、AI 模型管理、数字员工、即时聊天、内容审核和 RBAC 权限管理等功能。

## 主要功能

### 用户端

- 用户注册、登录及个人资料管理
- 私聊、群聊、好友管理、文件发送与聊天记录搜索
- 浏览并调用已启用的 AI 模型
- 选择数字员工进行流式对话
- 管理本人创建的群组、群公告和群文件

### 管理端

- 用户、角色和权限管理（RBAC）
- 自定义或使用预设数据源执行采集任务
- 查看采集任务、数据仓库和深度采集结果
- 配置、测试和切换 AI 模型
- 管理数字员工及其技能
- 使用自然语言进行智能问数
- 审核聊天内容和采集内容
- 管理群组、群文件并查看可视化大屏

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 用户端 | Vue 3、Vue Router、Pinia、Vite、Tailwind CSS |
| 管理端 | Vue 3、Vue Router、Pinia、Vite、Tailwind CSS、ECharts、ECharts GL |
| 后端 | Python、FastAPI、SQLAlchemy、Pydantic、JWT |
| 数据库 | MySQL 8.x（通过 PyMySQL 连接） |
| 数据采集 | Crawl4AI |
| AI 接入 | HTTPX、OpenAI 兼容接口 |

## 项目结构

```text
project/
├── user_frontend/       # 用户端，默认端口 5177
│   ├── public/
│   └── src/
├── admin_frontend/      # 管理端，默认端口 5174
│   ├── public/
│   └── src/
├── backend/             # FastAPI 后端，前端默认访问 8001 端口
│   ├── controller/      # API 路由与请求处理
│   ├── core/            # 配置、数据库、安全与内容审核
│   ├── dao/             # 数据访问层
│   ├── models/          # SQLAlchemy 数据模型
│   ├── schemas/         # Pydantic 数据结构
│   ├── service/         # 数据采集与深度分析服务
│   ├── main.py          # 后端入口
│   ├── init_db.py       # 默认管理员初始化脚本
│   └── init_rbac.py     # RBAC 初始数据脚本
├── admin_design/        # 管理端设计稿
└── use_design/          # 用户端设计稿
```

## 环境要求

- Python 3.10 或更高版本
- Node.js 18 或更高版本
- MySQL 8.x
- npm 9 或更高版本

## 快速开始

### 1. 创建数据库

登录 MySQL 后执行：

```sql
CREATE DATABASE data_analysis
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

### 2. 配置并启动后端

进入后端目录并创建虚拟环境：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux 或 macOS 使用：

```bash
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
pip install httpx crawl4ai
```

> 当前 `requirements.txt` 尚未包含 `httpx` 和 `crawl4ai`，因此需要额外安装。若要使用网页采集功能，还应执行 `crawl4ai-setup` 安装浏览器运行环境。

在 `backend` 目录下新建 `.env` 文件：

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

创建数据表并初始化管理员及 RBAC 数据：

```bash
python -c "import main; from init_db import init_db; init_db()"
python init_rbac.py
```

第一条命令会先加载全部 SQLAlchemy 模型并创建数据表，再调用管理员初始化函数。请不要直接运行 `python init_db.py`，否则 RBAC 关联模型尚未加载时可能出现 `user_roles` 映射错误。

启动后端：

```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

后端启动后可访问：

- API 根地址：<http://localhost:8001>
- 健康检查：<http://localhost:8001/health>
- Swagger 文档：<http://localhost:8001/docs>
- ReDoc 文档：<http://localhost:8001/redoc>

### 3. 启动用户端

打开新的终端：

```bash
cd user_frontend
npm ci
npm run dev
```

访问 <http://localhost:5177>。

普通用户可在登录页进入注册页面自行创建账号。

### 4. 启动管理端

再打开一个终端：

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

系统不会内置可直接调用的模型密钥。后端和管理端启动后，使用管理员账号进入“模型管理”，添加模型名称、接口地址、模型标识和 API Key，并进行连接测试。配置默认模型后，智能问数、数字员工、内容审核和用户端模型中心等功能才能正常调用 AI 服务。

模型接口应兼容常见的 OpenAI Chat Completions 请求格式。请勿将真实 API Key 提交到代码仓库。

## 常用命令

构建两个前端：

```bash
cd user_frontend
npm run build

cd ../admin_frontend
npm run build
```

检查后端关键文件语法：

```bash
cd backend
python -m py_compile main.py init_db.py init_rbac.py
```

## 常见问题

### 前端提示无法连接后端

确认后端运行在 `8001` 端口。当前前端源码中的 API 地址为 `http://localhost:8001`，使用其他端口会导致请求失败。

### 后端启动时报数据库连接错误

确认 MySQL 服务已经启动、`data_analysis` 数据库已经创建，并检查 `backend/.env` 中的用户名、密码和端口。`.env` 中的配置会覆盖代码里的开发默认值。

### 出现 `No module named 'httpx'` 或 `No module named 'crawl4ai'`

执行：

```bash
pip install httpx crawl4ai
```

### 数据采集任务无法启动浏览器

在已激活的 Python 虚拟环境中执行：

```bash
crawl4ai-setup
```

### 初始化脚本提示管理员已存在

管理员初始化函数只需执行一次。账号已存在时可忽略该提示，不要重复插入。

## 部署提示

当前项目按本地开发环境配置，两个前端中直接使用了 `localhost:8001`。部署到服务器前，需要将前端 API 地址改为实际后端地址，并同步调整 `backend/main.py` 中的 CORS 白名单。生产环境还应更换 JWT 密钥和默认管理员密码、启用 HTTPS，并通过环境变量管理数据库密码与模型密钥。
