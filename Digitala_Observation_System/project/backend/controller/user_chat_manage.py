"""
智能聊天子系统 - 用户端接口
- 群管理：群主/管理员可发公告、管控、封禁、解散等
- 文件管理：群内所有成员可查看群内收发的文件
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, desc
from typing import Optional
from datetime import datetime
import os

from core.database import get_db
from core.security import get_current_user
from models.user import User
from models.chat import (
    ChatRoom, ChatRoomMember, ChatMessage, ChatFile,
    RoomType, MemberRole, MessageStatus, RoomStatus,
)
from schemas.user import Response

router = APIRouter(prefix="/api/chat/manage", tags=["用户端-智能聊天子系统"])


# ===================== 权限校验辅助函数 =====================

def _check_room_admin(db: Session, room_id: int, user_id: int) -> ChatRoomMember:
    """校验用户是否为该群的群主或管理员，返回成员对象"""
    member = db.query(ChatRoomMember).filter(
        ChatRoomMember.room_id == room_id,
        ChatRoomMember.user_id == user_id,
        ChatRoomMember.is_digital_employee == False,
    ).first()
    if not member:
        raise HTTPException(status_code=403, detail="您不是该群成员")
    if member.role not in (MemberRole.owner, MemberRole.admin):
        raise HTTPException(status_code=403, detail="仅群主或管理员可执行此操作")
    return member


def _check_room_member(db: Session, room_id: int, user_id: int) -> ChatRoomMember:
    """校验用户是否为该群成员，返回成员对象"""
    member = db.query(ChatRoomMember).filter(
        ChatRoomMember.room_id == room_id,
        ChatRoomMember.user_id == user_id,
        ChatRoomMember.is_digital_employee == False,
    ).first()
    if not member:
        raise HTTPException(status_code=403, detail="您不是该群成员")
    return member


# ===================== 群管理 =====================

@router.get("/groups", response_model=Response)
def list_my_groups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取我管理的群组列表（仅返回我作为群主或管理员的群）"""
    # 查询当前用户作为群主或管理员的群
    my_admin_memberships = db.query(ChatRoomMember).filter(
        ChatRoomMember.user_id == current_user.id,
        ChatRoomMember.is_digital_employee == False,
        ChatRoomMember.role.in_([MemberRole.owner, MemberRole.admin]),
    ).all()

    room_ids = [m.room_id for m in my_admin_memberships]
    if not room_ids:
        return Response(code=200, message="success", data={"items": []})

    rooms = db.query(ChatRoom).filter(
        ChatRoom.id.in_(room_ids),
        ChatRoom.room_type == RoomType.group,
        ChatRoom.status != RoomStatus.dissolved,
    ).order_by(desc(ChatRoom.created_at)).all()

    items = []
    for r in rooms:
        member_count = db.query(ChatRoomMember).filter(ChatRoomMember.room_id == r.id).count()
        msg_count = db.query(ChatMessage).filter(ChatMessage.room_id == r.id).count()
        # 当前用户在该群的角色
        my_member = next((m for m in my_admin_memberships if m.room_id == r.id), None)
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
            "my_role": my_member.role.value if my_member else "member",
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else None,
        })

    return Response(code=200, message="success", data={"items": items})


@router.get("/groups/{group_id}", response_model=Response)
def get_group_detail(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """群详情（仅群主/管理员可访问）"""
    _check_room_admin(db, group_id, current_user.id)
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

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
        "created_at": room.created_at.strftime("%Y-%m-%d %H:%M:%S") if room.created_at else None,
    })


@router.get("/groups/{group_id}/members", response_model=Response)
def get_group_members(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查看群成员（仅群主/管理员可访问）"""
    _check_room_admin(db, group_id, current_user.id)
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
    current_user: User = Depends(get_current_user),
):
    """更新群状态：active/restricted/banned/dissolved（仅群主/管理员）"""
    member = _check_room_admin(db, group_id, current_user.id)
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    new_status = payload.get("status")
    ban_reason = payload.get("ban_reason")
    ban_until_str = payload.get("ban_until")

    try:
        status_enum = RoomStatus(new_status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"无效状态：{new_status}")

    # 解散群组仅群主可操作
    if status_enum == RoomStatus.dissolved and member.role != MemberRole.owner:
        raise HTTPException(status_code=403, detail="仅群主可解散群组")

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
    current_user: User = Depends(get_current_user),
):
    """解散群组（仅群主）"""
    member = _check_room_admin(db, group_id, current_user.id)
    if member.role != MemberRole.owner:
        raise HTTPException(status_code=403, detail="仅群主可解散群组")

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
    current_user: User = Depends(get_current_user),
):
    """发布系统群公告（仅群主/管理员，同时作为系统消息插入到群消息）"""
    _check_room_admin(db, group_id, current_user.id)
    room = db.query(ChatRoom).filter(ChatRoom.id == group_id, ChatRoom.room_type == RoomType.group).first()
    if not room:
        raise HTTPException(status_code=404, detail="群组不存在")

    content = (payload.get("content") or "").strip()
    if not content:
        raise HTTPException(status_code=400, detail="公告内容不能为空")

    room.announcement = content
    room.announcement_at = datetime.now()

    # 插入一条系统公告消息
    sys_msg = ChatMessage(
        room_id=group_id,
        sender_id=current_user.id,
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


# ===================== 文件管理 =====================

@router.get("/groups/{group_id}/files", response_model=Response)
def list_group_files(
    group_id: int,
    page: int = 1,
    page_size: int = 20,
    keyword: Optional[str] = None,
    file_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查看群内收发的文件列表（群内所有成员可访问）"""
    _check_room_member(db, group_id, current_user.id)

    # 查询该群内所有文件类型消息
    msg_query = db.query(ChatMessage).filter(
        ChatMessage.room_id == group_id,
        ChatMessage.message_type == "file",
        ChatMessage.file_url.isnot(None),
    )

    msgs = msg_query.all()
    if not msgs:
        return Response(code=200, message="success", data={
            "total": 0, "page": page, "page_size": page_size, "items": []
        })

    # 通过 file_url 提取 storage_name，再关联 ChatFile
    # file_url 格式：/api/chat/uploads/{storage_name}
    storage_to_msg = {}  # storage_name -> ChatMessage
    for m in msgs:
        if m.file_url:
            storage_name = m.file_url.split("/uploads/")[-1] if "/uploads/" in m.file_url else None
            if storage_name:
                storage_to_msg[storage_name] = m

    if not storage_to_msg:
        return Response(code=200, message="success", data={
            "total": 0, "page": page, "page_size": page_size, "items": []
        })

    # 查询 ChatFile
    query = db.query(ChatFile).filter(ChatFile.storage_name.in_(list(storage_to_msg.keys())))
    if keyword:
        query = query.filter(ChatFile.file_name.like(f"%{keyword}%"))
    if file_type:
        query = query.filter(ChatFile.file_type.like(f"%{file_type}%"))

    total = query.count()
    files = query.order_by(desc(ChatFile.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for f in files:
        msg = storage_to_msg.get(f.storage_name)
        sender = db.query(User).filter(User.id == msg.sender_id).first() if msg else None
        items.append({
            "id": f.id,
            "file_hash": f.file_hash,
            "file_name": f.file_name,
            "file_size": f.file_size,
            "file_type": f.file_type,
            "file_ext": f.file_ext,
            "storage_name": f.storage_name,
            "ref_count": f.ref_count,
            "sender_name": sender.name if sender else "未知",
            "sent_at": msg.created_at.strftime("%Y-%m-%d %H:%M:%S") if msg and msg.created_at else None,
            "created_at": f.created_at.strftime("%Y-%m-%d %H:%M:%S") if f.created_at else None,
            "url": f"/api/chat/uploads/{f.storage_name}",
        })

    return Response(code=200, message="success", data={
        "total": total, "page": page, "page_size": page_size, "items": items
    })


@router.get("/groups/{group_id}/files/stats", response_model=Response)
def group_files_stats(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """群内文件统计（群内所有成员可访问）"""
    _check_room_member(db, group_id, current_user.id)

    # 获取该群所有文件消息的 storage_name 列表
    msg_query = db.query(ChatMessage).filter(
        ChatMessage.room_id == group_id,
        ChatMessage.message_type == "file",
        ChatMessage.file_url.isnot(None),
    )
    storage_names = []
    for m in msg_query.all():
        if m.file_url and "/uploads/" in m.file_url:
            storage_names.append(m.file_url.split("/uploads/")[-1])

    if not storage_names:
        return Response(code=200, message="success", data={
            "total_files": 0, "total_size": 0, "total_ref": 0,
            "dedup_count": 0, "ext_stats": []
        })

    total_files = db.query(ChatFile).filter(ChatFile.storage_name.in_(storage_names)).count()
    total_size = db.query(func.sum(ChatFile.file_size)).filter(ChatFile.storage_name.in_(storage_names)).scalar() or 0
    total_ref = db.query(func.sum(ChatFile.ref_count)).filter(ChatFile.storage_name.in_(storage_names)).scalar() or 0
    ext_stats = db.query(
        ChatFile.file_ext, func.count(ChatFile.id), func.sum(ChatFile.file_size)
    ).filter(ChatFile.storage_name.in_(storage_names)).group_by(ChatFile.file_ext).all()

    return Response(code=200, message="success", data={
        "total_files": total_files,
        "total_size": int(total_size),
        "total_ref": int(total_ref),
        "dedup_count": max(0, int(total_ref) - int(total_files)),
        "ext_stats": [
            {"ext": e or "(无)", "count": c, "size": int(s or 0)}
            for e, c, s in ext_stats
        ],
    })


@router.delete("/files/{file_id}", response_model=Response)
def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除文件（仅文件上传者或群主/管理员可删除）"""
    f = db.query(ChatFile).filter(ChatFile.id == file_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="文件不存在")

    # 检查权限：文件上传者 或 该文件所在群的群主/管理员
    if f.uploaded_by != current_user.id:
        # 通过 storage_name 查找关联的消息
        msg = db.query(ChatMessage).filter(
            ChatMessage.file_url.like(f"%{f.storage_name}")
        ).first()
        if not msg:
            raise HTTPException(status_code=403, detail="无法删除：找不到文件关联的群")
        try:
            _check_room_admin(db, msg.room_id, current_user.id)
        except HTTPException:
            raise HTTPException(status_code=403, detail="仅文件上传者或群主/管理员可删除文件")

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
