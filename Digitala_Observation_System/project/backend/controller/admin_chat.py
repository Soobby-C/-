"""
智能聊天子系统 - 后台管理接口
- 群管理：列表、详情、成员查看、解散、管控、封禁、发系统群公告
- 文件管理：列表、详情、删除、统计
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, desc
from typing import Optional
from datetime import datetime
import os
import json

from core.database import get_db
from core.security import get_current_admin_user
from models.user import User
from models.chat import (
    ChatRoom, ChatRoomMember, ChatMessage, ChatFile,
    RoomType, MemberRole, MessageStatus, RoomStatus,
)
from schemas.user import Response

router = APIRouter(prefix="/api/admin/chat", tags=["后台-智能聊天子系统"])


# ===================== 群管理 =====================

@router.get("/groups", response_model=Response)
def list_groups(
    page: int = 1,
    page_size: int = 20,
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """群组列表（仅群聊）"""
    query = db.query(ChatRoom).filter(ChatRoom.room_type == RoomType.group)

    if keyword:
        query = query.filter(ChatRoom.name.like(f"%{keyword}%"))
    if status:
        try:
            query = query.filter(ChatRoom.status == RoomStatus(status))
        except ValueError:
            pass

    total = query.count()
    rooms = query.order_by(desc(ChatRoom.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for r in rooms:
        member_count = db.query(ChatRoomMember).filter(ChatRoomMember.room_id == r.id).count()
        msg_count = db.query(ChatMessage).filter(ChatMessage.room_id == r.id).count()
        creator = db.query(User).filter(User.id == r.created_by).first()
        items.append({
            "id": r.id,
            "name": r.name,
            "description": r.description,
            "avatar": r.avatar,
            "status": r.status.value if r.status else "active",
            "ban_until": r.ban_until.strftime("%Y-%m-%d %H:%M:%S") if r.ban_until else None,
            "ban_reason": r.ban_reason,
            "announcement": r.announcement,
            "announcement_at": r.announcement_at.strftime("%Y-%m-%d %H:%M:%S") if r.announcement_at else None,
            "member_count": member_count,
            "message_count": msg_count,
            "created_by": r.created_by,
            "creator_name": creator.name if creator else "未知",
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else None,
        })

    return Response(code=200, message="success", data={
        "total": total, "page": page, "page_size": page_size, "items": items
    })


@router.get("/groups/{group_id}", response_model=Response)
def get_group_detail(
    group_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """群详情"""
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    creator = db.query(User).filter(User.id == room.created_by).first()
    member_count = db.query(ChatRoomMember).filter(ChatRoomMember.room_id == room.id).count()
    msg_count = db.query(ChatMessage).filter(ChatMessage.room_id == room.id).count()

    return Response(code=200, message="success", data={
        "id": room.id,
        "name": room.name,
        "description": room.description,
        "avatar": room.avatar,
        "status": room.status.value if room.status else "active",
        "ban_until": room.ban_until.strftime("%Y-%m-%d %H:%M:%S") if room.ban_until else None,
        "ban_reason": room.ban_reason,
        "announcement": room.announcement,
        "announcement_at": room.announcement_at.strftime("%Y-%m-%d %H:%M:%S") if room.announcement_at else None,
        "member_count": member_count,
        "message_count": msg_count,
        "created_by": room.created_by,
        "creator_name": creator.name if creator else "未知",
        "created_at": room.created_at.strftime("%Y-%m-%d %H:%M:%S") if room.created_at else None,
    })


@router.get("/groups/{group_id}/members", response_model=Response)
def get_group_members(
    group_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """查看群成员"""
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    members = db.query(ChatRoomMember).filter(ChatRoomMember.room_id == group_id).all()
    items = []
    for m in members:
        user = db.query(User).filter(User.id == m.user_id).first()
        items.append({
            "id": m.id,
            "user_id": m.user_id,
            "username": user.username if user else "未知",
            "name": user.name if user else "未知",
            "avatar": user.avatar if user else None,
            "role": m.role.value if m.role else "member",
            "is_digital_employee": m.is_digital_employee,
            "employee_id": m.employee_id,
            "joined_at": m.joined_at.strftime("%Y-%m-%d %H:%M:%S") if m.joined_at else None,
        })
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.put("/groups/{group_id}/status", response_model=Response)
def update_group_status(
    group_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """更新群状态：active/restricted/banned/dissolved"""
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    new_status = payload.get("status")
    ban_reason = payload.get("ban_reason")
    ban_until_str = payload.get("ban_until")  # ISO 字符串或 None

    try:
        status_enum = RoomStatus(new_status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"无效状态：{new_status}")

    room.status = status_enum
    room.ban_reason = ban_reason

    if status_enum in (RoomStatus.banned, RoomStatus.restricted) and ban_until_str:
        try:
            room.ban_until = datetime.fromisoformat(ban_until_str)
        except Exception:
            room.ban_until = None
    else:
        room.ban_until = None

    db.commit()
    db.refresh(room)
    return Response(code=200, message="状态已更新", data={
        "id": room.id, "status": room.status.value,
        "ban_until": room.ban_until.strftime("%Y-%m-%d %H:%M:%S") if room.ban_until else None,
        "ban_reason": room.ban_reason,
    })


@router.delete("/groups/{group_id}", response_model=Response)
def dissolve_group(
    group_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """解散群组（软删除：标记为dissolved）"""
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    room.status = RoomStatus.dissolved
    db.commit()
    return Response(code=200, message="群组已解散", data={"id": room.id})


@router.post("/groups/{group_id}/announcement", response_model=Response)
def publish_announcement(
    group_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """发布系统群公告（同时作为系统消息插入到群消息）"""
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    content = (payload.get("content") or "").strip()
    if not content:
        raise HTTPException(status_code=400, detail="公告内容不能为空")

    room.announcement = content
    room.announcement_at = datetime.now()

    # 插入一条系统公告消息（sender_id 用管理员ID，message_type=system）
    sys_msg = ChatMessage(
        room_id=group_id,
        sender_id=admin.id,
        content=f"【系统公告】{content}",
        message_type="system",
        status=MessageStatus.normal,
    )
    db.add(sys_msg)
    db.commit()
    db.refresh(room)
    return Response(code=200, message="公告已发布", data={
        "id": room.id,
        "announcement": room.announcement,
        "announcement_at": room.announcement_at.strftime("%Y-%m-%d %H:%M:%S") if room.announcement_at else None,
    })


@router.get("/groups/stats/overview", response_model=Response)
def groups_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """群组统计概览"""
    total = db.query(ChatRoom).filter(ChatRoom.room_type == RoomType.group).count()
    active = db.query(ChatRoom).filter(ChatRoom.room_type == RoomType.group, ChatRoom.status == RoomStatus.active).count()
    restricted = db.query(ChatRoom).filter(ChatRoom.room_type == RoomType.group, ChatRoom.status == RoomStatus.restricted).count()
    banned = db.query(ChatRoom).filter(ChatRoom.room_type == RoomType.group, ChatRoom.status == RoomStatus.banned).count()
    dissolved = db.query(ChatRoom).filter(ChatRoom.room_type == RoomType.group, ChatRoom.status == RoomStatus.dissolved).count()
    total_members = db.query(ChatRoomMember).join(ChatRoom).filter(
        ChatRoom.room_type == RoomType.group
    ).count()
    return Response(code=200, message="success", data={
        "total": total, "active": active, "restricted": restricted,
        "banned": banned, "dissolved": dissolved, "total_members": total_members,
    })


# ===================== 文件管理 =====================

@router.get("/files", response_model=Response)
def list_files(
    page: int = 1,
    page_size: int = 20,
    keyword: Optional[str] = None,
    file_type: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """文件列表"""
    query = db.query(ChatFile)
    if keyword:
        query = query.filter(ChatFile.file_name.like(f"%{keyword}%"))
    if file_type:
        query = query.filter(ChatFile.file_type.like(f"%{file_type}%"))

    total = query.count()
    files = query.order_by(desc(ChatFile.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for f in files:
        uploader = db.query(User).filter(User.id == f.uploaded_by).first()
        items.append({
            "id": f.id,
            "file_hash": f.file_hash,
            "file_name": f.file_name,
            "file_size": f.file_size,
            "file_type": f.file_type,
            "file_ext": f.file_ext,
            "storage_name": f.storage_name,
            "ref_count": f.ref_count,
            "uploaded_by": f.uploaded_by,
            "uploader_name": uploader.name if uploader else "未知",
            "created_at": f.created_at.strftime("%Y-%m-%d %H:%M:%S") if f.created_at else None,
            "url": f"/api/chat/uploads/{f.storage_name}",
        })

    return Response(code=200, message="success", data={
        "total": total, "page": page, "page_size": page_size, "items": items
    })


@router.get("/files/stats/overview", response_model=Response)
def files_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """文件统计概览"""
    total_files = db.query(ChatFile).count()
    total_size = db.query(func.sum(ChatFile.file_size)).scalar() or 0
    total_ref = db.query(func.sum(ChatFile.ref_count)).scalar() or 0
    # 按扩展名分组统计
    ext_stats = db.query(
        ChatFile.file_ext, func.count(ChatFile.id), func.sum(ChatFile.file_size)
    ).group_by(ChatFile.file_ext).all()

    return Response(code=200, message="success", data={
        "total_files": total_files,
        "total_size": int(total_size),
        "total_ref": int(total_ref),
        "dedup_count": max(0, int(total_ref) - int(total_files)),  # 去重命中次数
        "ext_stats": [
            {"ext": e or "(无)", "count": c, "size": int(s or 0)}
            for e, c, s in ext_stats
        ],
    })


@router.delete("/files/{file_id}", response_model=Response)
def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    """删除文件（同时删除物理文件）"""
    f = db.query(ChatFile).filter(ChatFile.id == file_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="文件不存在")

    # 删除物理文件
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
    file_path = os.path.join(upload_dir, f.storage_name)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass

    db.delete(f)
    db.commit()
    return Response(code=200, message="文件已删除", data={"id": file_id})
