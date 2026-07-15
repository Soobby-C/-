"""智能问数控制器 - NL2SQL + 流式响应"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import text
import json
import asyncio
import re

from core.database import get_db
from core.security import get_current_admin_user
from models.user import User
from dao.ai_model_dao import AiModelDao
from schemas.user import Response

router = APIRouter(prefix="/api/admin", tags=["智能问数"])


# ==================== 请求模型 ====================

class AskRequest(BaseModel):
    question: str
    data_source: str = "all"  # chat / crawl / all
    model_id: Optional[int] = None


# ==================== 数据库 schema 描述 ====================

DB_SCHEMA = """
数据库: data_analysis (MySQL)

表1: chat_messages (聊天消息表)
- id: INT 主键
- room_id: INT 房间ID
- sender_id: INT 发送者ID (关联 users.id)
- content: TEXT 消息内容
- message_type: VARCHAR(20) 消息类型(text/image/file/emoji)
- status: ENUM 消息状态(normal/pending_review/blocked)
- risk_level: VARCHAR(20) 风险等级(low/medium/high)
- created_at: DATETIME 发送时间

表2: chat_rooms (聊天房间表)
- id: INT 主键
- name: VARCHAR(200) 群组名称
- room_type: ENUM 房间类型(private/group)
- created_by: INT 创建者ID
- created_at: DATETIME 创建时间

表3: users (用户表)
- id: INT 主键
- name: VARCHAR(100) 姓名
- username: VARCHAR(50) 账号
- role: ENUM 角色(admin/user)
- created_at: DATETIME 创建时间

表4: crawled_data (采集数据表)
- id: INT 主键
- source_id: INT 数据源ID
- source_name: VARCHAR(100) 数据源名称
- keyword: VARCHAR(200) 采集关键字
- title: VARCHAR(500) 标题
- url: VARCHAR(1000) 原始链接
- content: TEXT 内容
- summary: TEXT 摘要
- author: VARCHAR(100) 作者
- publish_date: VARCHAR(50) 发布日期
- status: VARCHAR(20) 状态(pending/saved/discarded)
- deep_status: VARCHAR(20) 深度采集状态(none/processing/completed/failed)
- ai_summary: TEXT AI摘要
- key_entities: TEXT 关键信息JSON
- created_at: DATETIME 采集时间

表5: crawl_sources (数据源表)
- id: INT 主键
- name: VARCHAR(100) 名称
- source_type: VARCHAR(20) 类型(sina/baidu/custom)
- enabled: BOOLEAN 是否启用
- total_crawled: INT 累计爬取数量
- created_at: DATETIME 创建时间

表6: moderation_logs (审核记录表)
- id: INT 主键
- audit_type: VARCHAR(20) 审核类型(chat/crawl)
- target_content: TEXT 审核内容
- target_user: VARCHAR(100) 相关用户
- ai_result: VARCHAR(20) AI结果
- ai_reason: TEXT AI理由
- status: VARCHAR(20) 状态(pending/actioned)
- action: VARCHAR(50) 操作
- created_at: DATETIME 审核时间
"""

# 危险SQL关键词（防止写操作）
DANGEROUS_KEYWORDS = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "GRANT", "REVOKE", "EXEC", "MERGE"]


def is_safe_sql(sql: str) -> bool:
    """检查SQL是否安全（只允许SELECT）"""
    sql_upper = sql.upper().strip()
    # 必须以SELECT开头
    if not sql_upper.startswith("SELECT"):
        return False
    # 检查危险关键词
    for kw in DANGEROUS_KEYWORDS:
        if re.search(r'\b' + kw + r'\b', sql_upper):
            return False
    return True


def build_nl2sql_prompt(question: str, data_source: str) -> str:
    """构建NL2SQL的系统提示词"""
    ds_hint = ""
    if data_source == "chat":
        ds_hint = "用户想查询聊天相关数据，主要使用 chat_messages、chat_rooms、users 表。"
    elif data_source == "crawl":
        ds_hint = "用户想查询采集相关数据，主要使用 crawled_data、crawl_sources 表。"
    else:
        ds_hint = "用户可以查询所有表的数据。"

    return f"""你是一个SQL专家。请将用户的自然语言问题转换为MySQL SQL查询语句。

{ds_hint}

{DB_SCHEMA}

重要规则：
1. 只能生成SELECT查询，禁止任何写操作
2. SQL必须兼容MySQL 8.0
3. 查询结果限制最多100行（添加 LIMIT 100）
4. 绝对不要使用 SELECT *，只查询需要的列（避免查询content、raw_data、deep_content等长文本字段）
5. 如果用户问的是统计/数量，使用 COUNT、GROUP BY 等聚合函数
6. 如果用户问的是趋势，按时间排序
7. 日期过滤使用 created_at 字段
8. 不要使用子查询中的LIMIT
9. 当用户问"覆盖率"时，使用类似 SELECT COUNT(CASE WHEN deep_status='completed' THEN 1 END)*100/COUNT(*) AS coverage FROM crawled_data 的写法

请只返回纯SQL语句，不要添加任何解释文字、markdown标记或代码块标记。
直接返回SQL语句本身。"""


def build_summary_prompt(question: str, sql: str, columns: list, rows: list) -> str:
    """构建结果总结的提示词"""
    # 限制数据量，并截断每个字段的值
    sample_rows = rows[:20]
    truncated_rows = []
    for row in sample_rows:
        truncated_row = {}
        for k, v in row.items():
            if v is None:
                truncated_row[k] = None
            elif isinstance(v, str) and len(v) > 50:
                truncated_row[k] = v[:50] + "..."
            else:
                truncated_row[k] = v
        truncated_rows.append(truncated_row)
    data_str = json.dumps(truncated_rows, ensure_ascii=False, default=str)
    columns_str = ", ".join(columns)

    return f"""用户问题：{question}

执行的SQL：{sql}

查询结果列：{columns_str}
查询结果数据（最多显示前20行）：{data_str}

请根据查询结果回答用户的问题。要求：
1. 用简洁的中文总结查询结果
2. 如果有数字统计，突出关键数字
3. 如果数据适合用图表展示，在回答最后添加一行标记：[CHART:图表类型]
   图表类型可选：bar（柱状图）、line（折线图）、pie（饼图）、table（表格）
   例如：[CHART:bar] 表示适合用柱状图展示
4. 不要提及SQL语句本身"""


async def call_model_stream(db: Session, model_id: Optional[int], system_prompt: str, user_prompt: str):
    """流式调用AI模型"""
    from controller.ai_model import _call_ai_model

    # 先获取非流式结果（因为_call_ai_model不支持流式）
    # 为了实现流式效果，我们将结果分块返回
    result = await _call_ai_model(db, model_id, system_prompt, user_prompt)
    return result


@router.post("/qa/ask")
async def ask_question(
    req: AskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """
    智能问数：自然语言 -> SQL -> 执行 -> 总结（流式响应）
    """
    # 获取模型
    if req.model_id:
        model = AiModelDao.get_by_id(db, req.model_id)
    else:
        model = AiModelDao.get_default(db)
    if not model or not model.is_active:
        return Response(code=400, message="没有可用的AI模型，请先配置", data=None)

    async def generate():
        try:
            # 步骤1：NL2SQL
            yield f"data: {json.dumps({'type': 'status', 'step': 'generating_sql', 'message': '正在生成SQL...'}, ensure_ascii=False)}\n\n"

            system_prompt = build_nl2sql_prompt(req.question, req.data_source)
            sql = await call_model_stream(db, req.model_id, system_prompt, req.question)

            # 清理SQL（移除markdown标记）
            sql = sql.strip()
            if sql.startswith("```"):
                sql = sql.split("\n", 1)[1] if "\n" in sql else sql[3:]
            if sql.endswith("```"):
                sql = sql[:-3]
            sql = sql.strip()

            yield f"data: {json.dumps({'type': 'sql', 'sql': sql}, ensure_ascii=False)}\n\n"

            # 步骤2：安全检查
            if not is_safe_sql(sql):
                yield f"data: {json.dumps({'type': 'error', 'message': '生成的SQL不安全，只允许SELECT查询'}, ensure_ascii=False)}\n\n"
                return

            # 步骤3：执行SQL
            yield f"data: {json.dumps({'type': 'status', 'step': 'executing', 'message': '正在执行查询...'}, ensure_ascii=False)}\n\n"

            try:
                result = db.execute(text(sql))
                columns = list(result.keys())
                rows = []
                for row in result.fetchall():
                    row_dict = {}
                    for col, val in zip(columns, row):
                        if hasattr(val, 'isoformat'):
                            row_dict[col] = val.isoformat()
                        elif isinstance(val, Decimal):
                            row_dict[col] = float(val)
                        else:
                            row_dict[col] = val
                    rows.append(row_dict)
            except Exception as e:
                yield f"data: {json.dumps({'type': 'error', 'message': f'SQL执行失败: {str(e)[:200]}'}, ensure_ascii=False)}\n\n"
                return

            # 发送查询结果
            yield f"data: {json.dumps({'type': 'data', 'columns': columns, 'rows': rows[:100], 'total': len(rows)}, ensure_ascii=False, default=str)}\n\n"

            # 步骤4：AI总结（分块流式返回）
            yield f"data: {json.dumps({'type': 'status', 'step': 'summarizing', 'message': '正在总结结果...'}, ensure_ascii=False)}\n\n"

            summary_prompt = build_summary_prompt(req.question, sql, columns, rows)
            summary = await call_model_stream(db, req.model_id, "你是一个数据分析助手，请用简洁的中文回答。", summary_prompt)

            # 提取图表类型标记
            chart_type = None
            chart_match = re.search(r'\[CHART:(\w+)\]', summary)
            if chart_match:
                chart_type = chart_match.group(1)
                summary = re.sub(r'\[CHART:\w+\]', '', summary).strip()

            # 将总结分块流式返回（模拟流式效果）
            chunk_size = 10
            for i in range(0, len(summary), chunk_size):
                chunk = summary[i:i + chunk_size]
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.03)

            # 发送图表信息
            if chart_type and len(rows) > 0:
                yield f"data: {json.dumps({'type': 'chart', 'chart_type': chart_type, 'columns': columns, 'rows': rows[:50]}, ensure_ascii=False)}\n\n"

            yield f"data: {json.dumps({'type': 'done'}, ensure_ascii=False)}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)[:200]}, ensure_ascii=False)}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/qa/suggestions")
def get_suggestions(
    data_source: str = "all",
    current_user: User = Depends(get_current_admin_user),
):
    """获取推荐问题"""
    chat_suggestions = [
        "今天有多少条聊天消息？",
        "最近7天每天的聊天消息数量趋势",
        "哪个用户发送消息最多？",
        "有多少条消息被标记为高风险？",
        "各聊天房间的消息数量排名",
    ]
    crawl_suggestions = [
        "今天采集了多少条数据？",
        "各数据源的采集数量排名",
        "深度采集完成的数据有多少条？",
        "最近7天采集趋势",
        "按关键字统计采集数量",
    ]
    all_suggestions = chat_suggestions[:2] + crawl_suggestions[:2] + ["各数据源的采集数量分布", "深度采集覆盖率是多少？"]

    if data_source == "chat":
        suggestions = chat_suggestions
    elif data_source == "crawl":
        suggestions = crawl_suggestions
    else:
        suggestions = all_suggestions

    return Response(code=200, message="success", data={"suggestions": suggestions})
