from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from core.database import engine, Base
from controller import admin_auth, user_auth, chat, rbac, ai_model, digital_employee, crawl
from controller import moderation as moderation_controller
from controller import intelligent_qa as intelligent_qa_controller
from controller import admin_chat
from controller import user_chat_manage
from models import chat as chat_models  # 导入聊天模型以创建表
from models import rbac as rbac_models  # 导入RBAC模型以创建表
from models import ai_model as ai_model_models  # 导入AI模型以创建表
from models import digital_employee as de_models  # 导入数字员工模型以创建表
from models import crawl as crawl_models  # 导入爬虫模型以创建表
from models import moderation as moderation_models  # 导入审核模型以创建表

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 数据库迁移：给已有表添加新字段（MySQL ALTER TABLE）
def _run_migrations():
    """自动给已有表添加新增字段，避免因字段缺失导致500错误"""
    from sqlalchemy import text, inspect
    insp = inspect(engine)

    migrations = [
        # chat_rooms 新增群管理字段
        ("chat_rooms", "status", "VARCHAR(10) NOT NULL DEFAULT 'active'"),
        ("chat_rooms", "ban_until", "DATETIME NULL"),
        ("chat_rooms", "ban_reason", "VARCHAR(500) NULL"),
        ("chat_rooms", "announcement", "TEXT NULL"),
        ("chat_rooms", "announcement_at", "DATETIME NULL"),
        # chat_files 新增字段
        ("chat_files", "file_hash", "VARCHAR(64) NOT NULL"),
        ("chat_files", "file_type", "VARCHAR(200) NULL"),
    ]

    with engine.connect() as conn:
        for table, column, col_def in migrations:
            if not insp.has_table(table):
                continue
            existing_cols = [c["name"] for c in insp.get_columns(table)]
            if column not in existing_cols:
                try:
                    conn.execute(text(f"ALTER TABLE `{table}` ADD COLUMN `{column}` {col_def}"))
                    conn.commit()
                    print(f"[迁移] 已添加字段: {table}.{column}")
                except Exception as e:
                    print(f"[迁移] 添加字段失败 {table}.{column}: {e}")

        # 修改已有字段长度（解决 Data too long 错误）
        modify_columns = [
            ("chat_files", "file_type", "VARCHAR(200) NULL"),
        ]
        for table, column, col_def in modify_columns:
            if not insp.has_table(table):
                continue
            try:
                conn.execute(text(f"ALTER TABLE `{table}` MODIFY COLUMN `{column}` {col_def}"))
                conn.commit()
                print(f"[迁移] 已修改字段: {table}.{column} -> {col_def}")
            except Exception as e:
                print(f"[迁移] 修改字段失败 {table}.{column}: {e}")

_run_migrations()

app = FastAPI(
    title="数智瞭望系统 API",
    description="数智瞭望系统后端接口",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:5176", "http://localhost:5177", "http://localhost:5178"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理：确保所有HTTP异常响应都包含CORS头
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    from fastapi.exceptions import HTTPException
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.status_code, "message": exc.detail, "data": None},
            headers={"Access-Control-Allow-Origin": request.headers.get("origin", "*"),
                     "Access-Control-Allow-Credentials": "true"}
        )
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": str(exc)[:200], "data": None},
        headers={"Access-Control-Allow-Origin": request.headers.get("origin", "*"),
                 "Access-Control-Allow-Credentials": "true"}
    )

# 注册路由
app.include_router(admin_auth.router)
app.include_router(user_auth.router)
app.include_router(chat.router)
app.include_router(rbac.router)
app.include_router(ai_model.router)
app.include_router(ai_model.user_router)
app.include_router(digital_employee.router)
app.include_router(digital_employee.user_router)
app.include_router(crawl.router)
app.include_router(moderation_controller.router)
app.include_router(intelligent_qa_controller.router)
app.include_router(admin_chat.router)
app.include_router(user_chat_manage.router)


@app.get("/")
def root():
    return {"message": "数智瞭望系统 API 运行正常"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
