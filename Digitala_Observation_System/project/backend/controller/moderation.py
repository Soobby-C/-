"""内容审核控制器"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, desc
import json
import asyncio

from core.database import get_db
from core.security import get_current_admin_user
from models.user import User
from models.chat import ChatMessage, ChatRoom, ChatRoomMember, RoomType, MessageStatus
from models.crawl import CrawledData
from models.moderation import ModerationLog
from models.ai_model import AiModel
from dao.ai_model_dao import AiModelDao
from schemas.user import Response

router = APIRouter(prefix="/api/admin", tags=["内容审核"])


# ==================== 请求模型 ====================

class AuditRequest(BaseModel):
    audit_type: str  # chat / crawl
    model_id: Optional[int] = None
    start_date: Optional[str] = None  # YYYY-MM-DD
    end_date: Optional[str] = None  # YYYY-MM-DD
    limit: int = 50


class ActionRequest(BaseModel):
    action: str  # pass/ban_user/ban_group/mark_positive/mark_negative/mark_normal
    target_id: int = None  # 用户ID或群聊ID（封禁时用）
    note: Optional[str] = None


# ==================== AI 审核提示词 ====================

CHAT_SYSTEM_PROMPT = """你是一个内容安全审核助手。请分析用户的聊天内容，判断其敏感度等级。

敏感度分为三级：
- normal（正常）：日常交流、工作讨论、无违规内容
- medium（中级）：涉及敏感话题、轻微不当言论、可能引起争议的内容、暗示性违规
- high（高级）：明确违规内容，包括但不限于：涉政敏感、暴力威胁、色情低俗、诈骗信息、人身攻击、泄露隐私、违法犯罪

请严格按照以下JSON格式输出，不要添加任何其他文字：
{
  "level": "normal|medium|high",
  "reason": "判定理由（简短说明）"
}"""

CRAWL_SYSTEM_PROMPT = """你是一个新闻内容情感分析助手。请分析采集到的新闻内容，判断其情感倾向。

情感分为三种：
- positive（正面）：积极、正面、利好、建设性的内容
- negative（负面）：消极、负面、灾害、事故、冲突、批评性内容
- normal（正常）：中性、客观报道、信息陈述

请严格按照以下JSON格式输出，不要添加任何其他文字：
{
  "sentiment": "positive|negative|normal",
  "reason": "判定理由（简短说明）"
}"""


# ==================== AI 调用 ====================

async def call_audit_model(db: Session, model_id: Optional[int], system_prompt: str, user_prompt: str) -> str:
    """调用AI模型进行审核"""
    from controller.ai_model import _call_ai_model
    return await _call_ai_model(db, model_id, system_prompt, user_prompt)


def parse_ai_result(ai_text: str) -> dict:
    """解析AI返回的JSON结果"""
    text = ai_text.strip()
    # 提取JSON
    if "```json" in text:
        start = text.find("```json") + 7
        end = text.find("```", start)
        if end > start:
            text = text[start:end].strip()
    elif "```" in text:
        start = text.find("```") + 3
        end = text.find("```", start)
        if end > start:
            text = text[start:end].strip()

    brace_start = text.find("{")
    brace_end = text.rfind("}")
    if brace_start >= 0 and brace_end > brace_start:
        text = text[brace_start:brace_end + 1]

    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return {}


# ==================== API 接口 ====================

@router.get("/moderation/logs", response_model=Response)
def get_moderation_logs(
    audit_type: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取审核记录列表"""
    query = db.query(ModerationLog)
    if audit_type:
        query = query.filter(ModerationLog.audit_type == audit_type)
    if status:
        query = query.filter(ModerationLog.status == status)

    total = query.count()
    items = query.order_by(desc(ModerationLog.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    return Response(code=200, message="success", data={
        "items": [log_to_dict(log) for log in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    })


@router.get("/moderation/all-content", response_model=Response)
def get_all_content(
    content_type: str = "chat",  # chat / crawl
    audited: Optional[str] = None,  # None=全部, "yes"=已审核, "no"=未审核
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取全部内容（含审核状态），包括未审核的"""
    items = []
    total = 0

    if content_type == "chat":
        query = db.query(ChatMessage).filter(
            ChatMessage.message_type == "text",
            ChatMessage.content != ""
        )
        # 获取已审核的聊天消息ID及审核记录
        audited_logs = db.query(ModerationLog).filter(ModerationLog.audit_type == "chat").all()
        audited_map = {log.target_id: log for log in audited_logs}

        if audited == "yes":
            # 只看已审核的
            audited_ids = list(audited_map.keys())
            if not audited_ids:
                return Response(code=200, message="success", data={"items": [], "total": 0, "page": page, "page_size": page_size})
            query = query.filter(ChatMessage.id.in_(audited_ids))
        elif audited == "no":
            # 只看未审核的
            audited_ids = list(audited_map.keys())
            if audited_ids:
                query = query.filter(~ChatMessage.id.in_(audited_ids))

        total = query.count()
        msgs = query.order_by(desc(ChatMessage.created_at)).offset((page - 1) * page_size).limit(page_size).all()

        for msg in msgs:
            sender = db.query(User).filter(User.id == msg.sender_id).first()
            username = sender.username if sender else f"用户{msg.sender_id}"
            room = db.query(ChatRoom).filter(ChatRoom.id == msg.room_id).first()
            log = audited_map.get(msg.id)

            items.append({
                "id": msg.id,
                "content_type": "chat",
                "target_id": msg.id,
                "content": msg.content[:500] if msg.content else "",
                "source": username,
                "room": room.name if room else "私聊",
                "is_audited": msg.id in audited_map,
                "audit_id": log.id if log else None,
                "ai_result": log.ai_result if log else None,
                "ai_reason": log.ai_reason if log else None,
                "status": log.status if log else None,
                "action": log.action if log else None,
                "created_at": msg.created_at.isoformat() if msg.created_at else None,
                "audited_at": log.created_at.isoformat() if log and log.created_at else None,
            })

    elif content_type == "crawl":
        query = db.query(CrawledData).filter(
            CrawledData.content != None,
            CrawledData.content != ""
        )
        audited_logs = db.query(ModerationLog).filter(ModerationLog.audit_type == "crawl").all()
        audited_map = {log.target_id: log for log in audited_logs}

        if audited == "yes":
            audited_ids = list(audited_map.keys())
            if not audited_ids:
                return Response(code=200, message="success", data={"items": [], "total": 0, "page": page, "page_size": page_size})
            query = query.filter(CrawledData.id.in_(audited_ids))
        elif audited == "no":
            audited_ids = list(audited_map.keys())
            if audited_ids:
                query = query.filter(~CrawledData.id.in_(audited_ids))

        total = query.count()
        data_items = query.order_by(desc(CrawledData.created_at)).offset((page - 1) * page_size).limit(page_size).all()

        for item in data_items:
            log = audited_map.get(item.id)
            items.append({
                "id": item.id,
                "content_type": "crawl",
                "target_id": item.id,
                "content": (item.content or item.summary or item.title or "")[:500],
                "title": item.title or "",
                "source": item.source_name or "未知",
                "is_audited": item.id in audited_map,
                "audit_id": log.id if log else None,
                "ai_result": log.ai_result if log else None,
                "ai_reason": log.ai_reason if log else None,
                "status": log.status if log else None,
                "action": log.action if log else None,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "audited_at": log.created_at.isoformat() if log and log.created_at else None,
            })

    return Response(code=200, message="success", data={
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    })


@router.get("/moderation/stats", response_model=Response)
def get_moderation_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取审核统计"""
    total = db.query(ModerationLog).count()
    pending = db.query(ModerationLog).filter(ModerationLog.status == "pending").count()
    actioned = db.query(ModerationLog).filter(ModerationLog.status == "actioned").count()

    # 聊天审核统计
    chat_total = db.query(ModerationLog).filter(ModerationLog.audit_type == "chat").count()
    chat_normal = db.query(ModerationLog).filter(
        ModerationLog.audit_type == "chat", ModerationLog.ai_result == "chat-normal"
    ).count()
    chat_medium = db.query(ModerationLog).filter(
        ModerationLog.audit_type == "chat", ModerationLog.ai_result == "chat-medium"
    ).count()
    chat_high = db.query(ModerationLog).filter(
        ModerationLog.audit_type == "chat", ModerationLog.ai_result == "chat-high"
    ).count()

    # 采集审核统计
    crawl_total = db.query(ModerationLog).filter(ModerationLog.audit_type == "crawl").count()
    crawl_positive = db.query(ModerationLog).filter(
        ModerationLog.audit_type == "crawl", ModerationLog.ai_result == "crawl-positive"
    ).count()
    crawl_negative = db.query(ModerationLog).filter(
        ModerationLog.audit_type == "crawl", ModerationLog.ai_result == "crawl-negative"
    ).count()
    crawl_normal = db.query(ModerationLog).filter(
        ModerationLog.audit_type == "crawl", ModerationLog.ai_result == "crawl-normal"
    ).count()

    return Response(code=200, message="success", data={
        "total": total, "pending": pending, "actioned": actioned,
        "chat": {"total": chat_total, "normal": chat_normal, "medium": chat_medium, "high": chat_high},
        "crawl": {"total": crawl_total, "positive": crawl_positive, "negative": crawl_negative, "normal": crawl_normal},
    })


@router.post("/moderation/audit", response_model=Response)
async def run_audit(
    req: AuditRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """执行AI智能审核"""
    # 获取模型信息
    if req.model_id:
        model = AiModelDao.get_by_id(db, req.model_id)
    else:
        model = AiModelDao.get_default(db)
    if not model or not model.is_active:
        return Response(code=400, message="没有可用的AI模型，请先配置", data=None)

    # 解析日期范围
    start_dt = None
    end_dt = None
    if req.start_date:
        start_dt = datetime.strptime(req.start_date, "%Y-%m-%d")
    if req.end_date:
        end_dt = datetime.strptime(req.end_date, "%Y-%m-%d") + timedelta(days=1)

    results = []

    if req.audit_type == "chat":
        # 审核聊天消息
        query = db.query(ChatMessage).filter(
            ChatMessage.message_type == "text",
            ChatMessage.content != ""
        )
        if start_dt:
            query = query.filter(ChatMessage.created_at >= start_dt)
        if end_dt:
            query = query.filter(ChatMessage.created_at < end_dt)

        # 排除已审核的消息（在数据库层面过滤，避免取出的全是已审核的导致结果为0）
        audited_ids = db.query(ModerationLog.target_id).filter(
            ModerationLog.audit_type == "chat"
        ).all()
        audited_id_set = [row[0] for row in audited_ids]
        if audited_id_set:
            query = query.filter(~ChatMessage.id.in_(audited_id_set))

        messages = query.order_by(desc(ChatMessage.created_at)).limit(req.limit).all()

        for msg in messages:
            # 获取发送者用户名
            sender = db.query(User).filter(User.id == msg.sender_id).first()
            username = sender.username if sender else f"用户{msg.sender_id}"

            # 获取房间信息
            room = db.query(ChatRoom).filter(ChatRoom.id == msg.room_id).first()

            content = msg.content[:500] if msg.content else ""
            user_prompt = f"用户：{username}\n房间：{room.name if room else '私聊'}\n内容：{content}"

            try:
                ai_text = await call_audit_model(db, req.model_id, CHAT_SYSTEM_PROMPT, user_prompt)
                parsed = parse_ai_result(ai_text)
                level = parsed.get("level", "normal")
                reason = parsed.get("reason", "")

                log = ModerationLog(
                    audit_type="chat",
                    target_id=msg.id,
                    target_content=content,
                    target_user=username,
                    ai_model_id=model.id,
                    ai_model_name=model.name,
                    ai_result=f"chat-{level}",
                    ai_reason=reason,
                    ai_raw_response=ai_text[:1000],
                    status="pending" if level != "normal" else "actioned",
                    action="auto_pass" if level == "normal" else None,
                    action_by="AI" if level == "normal" else None,
                    action_at=datetime.now() if level == "normal" else None,
                )
                db.add(log)
                results.append({"id": msg.id, "user": username, "level": level, "reason": reason})
            except Exception as e:
                results.append({"id": msg.id, "user": username, "level": "error", "reason": str(e)[:100]})

    elif req.audit_type == "crawl":
        # 审核采集数据
        query = db.query(CrawledData).filter(
            CrawledData.content != None,
            CrawledData.content != ""
        )
        if start_dt:
            query = query.filter(CrawledData.created_at >= start_dt)
        if end_dt:
            query = query.filter(CrawledData.created_at < end_dt)

        # 排除已审核的采集数据（在数据库层面过滤）
        audited_ids = db.query(ModerationLog.target_id).filter(
            ModerationLog.audit_type == "crawl"
        ).all()
        audited_id_set = [row[0] for row in audited_ids]
        if audited_id_set:
            query = query.filter(~CrawledData.id.in_(audited_id_set))

        items = query.order_by(desc(CrawledData.created_at)).limit(req.limit).all()

        for item in items:
            content = (item.content or item.summary or item.title or "")[:500]
            user_prompt = f"标题：{item.title or '无'}\n来源：{item.source_name or '未知'}\n内容：{content}"

            try:
                ai_text = await call_audit_model(db, req.model_id, CRAWL_SYSTEM_PROMPT, user_prompt)
                parsed = parse_ai_result(ai_text)
                sentiment = parsed.get("sentiment", "normal")
                reason = parsed.get("reason", "")

                log = ModerationLog(
                    audit_type="crawl",
                    target_id=item.id,
                    target_content=content,
                    target_source=item.source_name,
                    ai_model_id=model.id,
                    ai_model_name=model.name,
                    ai_result=f"crawl-{sentiment}",
                    ai_reason=reason,
                    ai_raw_response=ai_text[:1000],
                    status="pending",
                )
                db.add(log)
                results.append({"id": item.id, "title": item.title, "sentiment": sentiment, "reason": reason})
            except Exception as e:
                results.append({"id": item.id, "title": item.title, "sentiment": "error", "reason": str(e)[:100]})

    db.commit()
    return Response(code=200, message=f"审核完成，共处理 {len(results)} 条", data={"results": results, "count": len(results)})


@router.post("/moderation/{log_id}/action", response_model=Response)
def take_action(
    log_id: int,
    req: ActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """对审核记录执行操作"""
    log = db.query(ModerationLog).filter(ModerationLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="审核记录不存在")

    log.action = req.action
    log.action_by = current_user.username
    log.action_at = datetime.now()
    log.status = "actioned"

    # 聊天高级操作
    if log.audit_type == "chat" and req.action in ("ban_user", "ban_group"):
        msg = db.query(ChatMessage).filter(ChatMessage.id == log.target_id).first()
        if msg:
            if req.action == "ban_user":
                # 封禁用户：将该用户所有消息标记为blocked
                db.query(ChatMessage).filter(ChatMessage.sender_id == msg.sender_id).update(
                    {ChatMessage.status: MessageStatus.blocked}
                )
            elif req.action == "ban_group":
                # 封禁群聊：将整个房间的消息标记为blocked
                db.query(ChatMessage).filter(ChatMessage.room_id == msg.room_id).update(
                    {ChatMessage.status: MessageStatus.blocked}
                )

    db.commit()
    db.refresh(log)
    return Response(code=200, message="操作成功", data=log_to_dict(log))


# ==================== 辅助函数 ====================

def log_to_dict(log: ModerationLog) -> dict:
    return {
        "id": log.id,
        "audit_type": log.audit_type,
        "target_id": log.target_id,
        "target_content": log.target_content,
        "target_user": log.target_user,
        "target_source": log.target_source,
        "ai_model_name": log.ai_model_name,
        "ai_result": log.ai_result,
        "ai_reason": log.ai_reason,
        "status": log.status,
        "action": log.action,
        "action_by": log.action_by,
        "action_at": log.action_at.isoformat() if log.action_at else None,
        "created_at": log.created_at.isoformat() if log.created_at else None,
    }
