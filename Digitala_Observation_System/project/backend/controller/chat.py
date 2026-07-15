from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import Optional, List
import json, os, uuid, hashlib
from datetime import datetime

from core.database import get_db
from core.security import get_current_user_id
from core.content_review import ai_content_review
from dao.chat_dao import ChatDao
from dao.user_dao import UserDao
from models.chat import ChatRoom, ChatRoomMember, ChatMessage, ChatFile, RoomType, MemberRole, MessageStatus, RoomStatus
from models.chat import FriendRequest, Friendship, FriendRequestStatus
from models.user import User
from models.digital_employee import DigitalEmployee
from dao.digital_employee_dao import DigitalEmployeeDao
from schemas.chat import (
    ChatRoomCreate, SendMessageRequest, EmployeeReplyRequest, UpdateRoomRequest,
    SendFriendRequest, HandleFriendRequest,
    Response
)

router = APIRouter(prefix="/api/chat", tags=["chat"])

# ============ WebSocket连接管理器 ============
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, WebSocket] = {}
        self.user_rooms: dict[int, set] = {}
        self.user_last_seen: dict[int, datetime] = {}  # 用户最后在线时间

    async def connect(self, user_id: int, websocket: WebSocket):
        # 注意：accept() 已在 websocket_endpoint 中调用，此处不再重复调用
        self.active_connections[user_id] = websocket
        if user_id not in self.user_rooms:
            self.user_rooms[user_id] = set()

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            self.user_last_seen[user_id] = datetime.now()
            del self.active_connections[user_id]

    def join_room(self, user_id: int, room_id: int):
        if user_id not in self.user_rooms:
            self.user_rooms[user_id] = set()
        self.user_rooms[user_id].add(room_id)

    def leave_room(self, user_id: int, room_id: int):
        if user_id in self.user_rooms:
            self.user_rooms[user_id].discard(room_id)

    def is_online(self, user_id: int) -> bool:
        return user_id in self.active_connections

    async def send_to_room(self, room_id: int, message: dict, exclude_user_id: int = None):
        for uid, ws in list(self.active_connections.items()):
            if uid != exclude_user_id and room_id in self.user_rooms.get(uid, set()):
                try:
                    await ws.send_json(message)
                except Exception:
                    pass

    async def send_to_user(self, user_id: int, message: dict):
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

# ============ 文件上传目录 ============
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ============ WebSocket端点 ============
@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    user_id = None
    try:
        auth_msg = await websocket.receive_json()
        if auth_msg.get("type") != "auth":
            await websocket.send_json({"type": "error", "message": "需要先认证"})
            return

        from core.security import verify_token
        payload = verify_token(auth_msg.get("token", ""))
        if not payload:
            await websocket.send_json({"type": "error", "message": "token无效"})
            return

        user_id = payload.get("sub")
        if not user_id:
            await websocket.send_json({"type": "error", "message": "用户信息无效"})
            return

        await manager.connect(user_id, websocket)
        await websocket.send_json({"type": "connected", "user_id": user_id})

        # 自动加入用户所有房间
        db = next(get_db())
        rooms = ChatDao.get_user_rooms(db, user_id)
        for room in rooms:
            manager.join_room(user_id, room.id)

        # 推送离线消息（最近100条未读）
        for room in rooms:
            unread = ChatDao.get_unread_messages(db, room.id, user_id, limit=100)
            for msg in unread:
                sender = UserDao.get_user_by_id(db, msg.sender_id)
                await websocket.send_json({
                    "type": "new_message",
                    "message": {
                        "id": msg.id, "room_id": msg.room_id,
                        "sender_id": msg.sender_id,
                        "sender_name": sender.name if sender else "未知",
                        "content": msg.content,
                        "message_type": msg.message_type,
                        "file_name": msg.file_name,
                        "file_size": msg.file_size,
                        "file_url": msg.file_url,
                        "status": msg.status,
                        "created_at": msg.created_at.isoformat() if msg.created_at else None,
                    }
                })

        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "join_room":
                manager.join_room(user_id, data.get("room_id"))
                await websocket.send_json({"type": "room_joined", "room_id": data.get("room_id")})
            elif msg_type == "leave_room":
                manager.leave_room(user_id, data.get("room_id"))
                await websocket.send_json({"type": "room_left", "room_id": data.get("room_id")})
            elif msg_type == "typing":
                await manager.send_to_room(data.get("room_id"), {
                    "type": "typing", "user_id": user_id, "room_id": data.get("room_id")
                }, exclude_user_id=user_id)

    except WebSocketDisconnect:
        manager.disconnect(user_id)
    except Exception:
        manager.disconnect(user_id)


# ============ 聊天室API ============
@router.post("/rooms", response_model=Response)
async def create_room(request: ChatRoomCreate, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.create_room(db, request.name, "group", user_id, request.description)
    ChatDao.add_member(db, room.id, user_id, "owner")
    creator = UserDao.get_user_by_id(db, user_id)
    for uid in request.member_ids:
        if uid != user_id:
            ChatDao.add_member(db, room.id, uid, "member")
            # 通知被邀请的成员
            await manager.send_to_user(uid, {
                "type": "added_to_room",
                "room_id": room.id,
                "room_name": room.name,
                "invited_by": creator.name if creator else "未知",
            })
    # 添加数字员工到群组
    employee_ids = request.employee_ids or []
    for eid in employee_ids:
        emp = DigitalEmployeeDao.get_by_id(db, eid)
        if emp:
            # 为数字员工创建一个虚拟用户记录（如果不存在）
            emp_user = db.query(User).filter(User.username == f"employee_{eid}").first()
            if not emp_user:
                emp_user = User(name=emp.name, username=f"employee_{eid}", hashed_password="virtual_no_login", role="user")
                db.add(emp_user)
                db.commit()
                db.refresh(emp_user)
            # 添加为群成员，标记为数字员工
            ChatDao.add_member(db, room.id, emp_user.id, "member", is_digital_employee=True, employee_id=eid)
    return Response(code=200, message="群组创建成功", data={"room_id": room.id})


@router.get("/rooms", response_model=Response)
def get_my_rooms(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    rooms = ChatDao.get_user_rooms(db, user_id)
    result = []
    for room in rooms:
        member_count = ChatDao.get_member_count(db, room.id)
        last_msg = ChatDao.get_last_message(db, room.id)
        unread_count = ChatDao.get_unread_count(db, room.id, user_id)

        display_name = room.name
        if room.room_type == RoomType.private:
            members = ChatDao.get_room_members(db, room.id)
            for m in members:
                if m.user_id != user_id:
                    u = UserDao.get_user_by_id(db, m.user_id)
                    display_name = u.name if u else "私聊"
                    break
            display_name = display_name or "私聊"

        last_display = last_msg.content if last_msg else None
        if last_msg and last_msg.message_type == "file":
            last_display = f"[文件] {last_msg.file_name or '文件'}"
        elif last_msg and last_msg.message_type == "image":
            last_display = "[图片]"

        result.append({
            "id": room.id,
            "name": room.name,
            "display_name": display_name,
            "room_type": room.room_type,
            "avatar": room.avatar,
            "description": room.description,
            "created_by": room.created_by,
            "created_at": room.created_at,
            "updated_at": room.updated_at,
            "member_count": member_count,
            "last_message": last_display,
            "last_message_type": last_msg.message_type if last_msg else None,
            "last_message_time": last_msg.created_at if last_msg else None,
            "unread_count": unread_count,
        })
    return Response(code=200, message="success", data={"rooms": result})


@router.get("/rooms/{room_id}", response_model=Response)
def get_room_detail(room_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    member = ChatDao.get_member(db, room_id, user_id)
    if not member:
        raise HTTPException(status_code=403, detail="你不是该房间成员")

    members = ChatDao.get_room_members(db, room_id)
    member_list = []
    for m in members:
        u = UserDao.get_user_by_id(db, m.user_id)
        member_info = {
            "id": m.id, "user_id": m.user_id,
            "user_name": u.name if u else "未知",
            "user_username": u.username if u else "",
            "role": m.role, "joined_at": m.joined_at,
            "is_digital_employee": m.is_digital_employee if hasattr(m, 'is_digital_employee') else False,
            "employee_id": m.employee_id if hasattr(m, 'employee_id') else None,
        }
        # 如果是数字员工，用数字员工名称覆盖
        if m.is_digital_employee and m.employee_id:
            emp = DigitalEmployeeDao.get_by_id(db, m.employee_id)
            if emp:
                member_info["user_name"] = emp.name
        member_list.append(member_info)

    # 统计消息数
    message_count = db.query(ChatMessage).filter(ChatMessage.room_id == room_id).count()

    return Response(code=200, message="success", data={
        "room": {
            "id": room.id, "name": room.name, "room_type": room.room_type,
            "avatar": room.avatar, "description": room.description,
            "created_by": room.created_by,
            "created_at": room.created_at, "updated_at": room.updated_at,
            "status": room.status.value if hasattr(room, 'status') and room.status else "active",
            "announcement": room.announcement if hasattr(room, 'announcement') else None,
            "announcement_at": room.announcement_at if hasattr(room, 'announcement_at') else None,
            "ban_reason": room.ban_reason if hasattr(room, 'ban_reason') else None,
            "ban_until": room.ban_until if hasattr(room, 'ban_until') else None,
        },
        "members": member_list,
        "member_count": len(member_list),
        "message_count": message_count,
    })


@router.post("/rooms/{room_id}/join", response_model=Response)
async def join_room(room_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    if room.room_type != RoomType.group:
        raise HTTPException(status_code=400, detail="只能加入群聊")
    if ChatDao.get_member(db, room_id, user_id):
        raise HTTPException(status_code=400, detail="你已经是该群成员")

    ChatDao.add_member(db, room_id, user_id, "member")
    manager.join_room(user_id, room_id)
    u = UserDao.get_user_by_id(db, user_id)
    members = ChatDao.get_room_members(db, room_id)
    for m in members:
        if m.user_id != user_id:
            await manager.send_to_user(m.user_id, {
                "type": "member_joined", "room_id": room_id,
                "user_id": user_id, "user_name": u.name if u else "未知",
            })
    return Response(code=200, message="加入成功")


@router.post("/rooms/{room_id}/invite", response_model=Response)
async def invite_members(room_id: int, user_ids: List[int], user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """邀请成员加入群聊"""
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    if room.room_type != RoomType.group:
        raise HTTPException(status_code=400, detail="只能邀请加入群聊")
    if not ChatDao.get_member(db, room_id, user_id):
        raise HTTPException(status_code=403, detail="你不是该群成员，无法邀请")

    inviter = UserDao.get_user_by_id(db, user_id)
    added_count = 0
    for uid in user_ids:
        if uid == user_id:
            continue
        if ChatDao.get_member(db, room_id, uid):
            continue
        ChatDao.add_member(db, room_id, uid, "member")
        added_count += 1
        # 通知被邀请的成员
        await manager.send_to_user(uid, {
            "type": "added_to_room",
            "room_id": room_id,
            "room_name": room.name,
            "invited_by": inviter.name if inviter else "未知",
        })
        # 通知群内其他成员
        u = UserDao.get_user_by_id(db, uid)
        existing_members = ChatDao.get_room_members(db, room_id)
        for m in existing_members:
            if m.user_id != uid and m.user_id != user_id:
                await manager.send_to_user(m.user_id, {
                    "type": "member_joined", "room_id": room_id,
                    "user_id": uid, "user_name": u.name if u else "未知",
                })

    return Response(code=200, message=f"已邀请{added_count}人加入群聊")


@router.post("/rooms/{room_id}/invite-employees", response_model=Response)
async def invite_employees(room_id: int, employee_ids: List[int], user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """邀请数字员工加入群聊"""
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    if room.room_type != RoomType.group:
        raise HTTPException(status_code=400, detail="只能邀请加入群聊")
    if not ChatDao.get_member(db, room_id, user_id):
        raise HTTPException(status_code=403, detail="你不是该群成员，无法邀请")

    added_count = 0
    for eid in employee_ids:
        emp = DigitalEmployeeDao.get_by_id(db, eid)
        if not emp:
            continue
        # 为数字员工创建虚拟用户（如果不存在）
        emp_user = db.query(User).filter(User.username == f"employee_{eid}").first()
        if not emp_user:
            emp_user = User(name=emp.name, username=f"employee_{eid}", hashed_password="virtual_no_login", role="user")
            db.add(emp_user)
            db.commit()
            db.refresh(emp_user)
        # 检查是否已在群中
        if ChatDao.get_member(db, room_id, emp_user.id):
            continue
        ChatDao.add_member(db, room_id, emp_user.id, "member", is_digital_employee=True, employee_id=eid)
        added_count += 1
        # 通知群内其他成员
        existing_members = ChatDao.get_room_members(db, room_id)
        for m in existing_members:
            if m.user_id != emp_user.id and m.user_id != user_id:
                await manager.send_to_user(m.user_id, {
                    "type": "member_joined", "room_id": room_id,
                    "user_id": emp_user.id, "user_name": emp.name,
                })

    return Response(code=200, message=f"已邀请{added_count}个数字员工加入群聊")


@router.post("/rooms/{room_id}/leave", response_model=Response)
async def leave_room(room_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    member = ChatDao.get_member(db, room_id, user_id)
    if not member:
        raise HTTPException(status_code=400, detail="你不是该群成员")
    if member.role == MemberRole.owner:
        raise HTTPException(status_code=400, detail="群主不能退出群聊")

    ChatDao.remove_member(db, room_id, user_id)
    manager.leave_room(user_id, room_id)
    u = UserDao.get_user_by_id(db, user_id)
    members = ChatDao.get_room_members(db, room_id)
    for m in members:
        if m.user_id != user_id:
            await manager.send_to_user(m.user_id, {
                "type": "member_left", "room_id": room_id,
                "user_id": user_id, "user_name": u.name if u else "未知",
            })
    return Response(code=200, message="退出成功")


@router.post("/rooms/{room_id}/dissolve", response_model=Response)
async def dissolve_room(room_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    member = ChatDao.get_member(db, room_id, user_id)
    if not member or member.role != MemberRole.owner:
        raise HTTPException(status_code=403, detail="只有群主可以解散群组")

    members = ChatDao.get_room_members(db, room_id)
    for m in members:
        manager.leave_room(m.user_id, room_id)
    ChatDao.delete_room(db, room)
    for m in members:
        if m.user_id != user_id:
            await manager.send_to_user(m.user_id, {"type": "room_dissolved", "room_id": room_id})
    return Response(code=200, message="群组已解散")


@router.put("/rooms/{room_id}", response_model=Response)
def update_room(room_id: int, request: UpdateRoomRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    member = ChatDao.get_member(db, room_id, user_id)
    if not member or member.role not in [MemberRole.owner, MemberRole.admin]:
        raise HTTPException(status_code=403, detail="只有群主或管理员可以修改")
    ChatDao.update_room(db, room, request.name, request.description)
    return Response(code=200, message="更新成功")


@router.post("/rooms/private", response_model=Response)
def create_private_chat(target_user_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    my_rooms = ChatDao.get_user_rooms(db, user_id)
    for room in my_rooms:
        if room.room_type == RoomType.private:
            members = ChatDao.get_room_members(db, room.id)
            member_ids = [m.user_id for m in members]
            if target_user_id in member_ids and user_id in member_ids:
                return Response(code=200, message="success", data={"room_id": room.id, "exists": True})

    room = ChatDao.create_room(db, None, "private", user_id)
    ChatDao.add_member(db, room.id, user_id, "member")
    ChatDao.add_member(db, room.id, target_user_id, "member")
    return Response(code=200, message="单聊创建成功", data={"room_id": room.id, "exists": False})


# ============ 消息API ============
@router.post("/messages", response_model=Response)
async def send_message(request: SendMessageRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    room = ChatDao.get_room(db, request.room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    if not ChatDao.get_member(db, request.room_id, user_id):
        raise HTTPException(status_code=403, detail="你不是该房间成员")

    review_status, risk_level, risk_reason = ai_content_review(request.content)

    msg = ChatDao.create_message(
        db, request.room_id, user_id, request.content,
        request.message_type, review_status, risk_level, risk_reason,
        file_name=request.file_name, file_size=request.file_size, file_url=request.file_url
    )

    sender = UserDao.get_user_by_id(db, user_id)
    msg_data = {
        "id": msg.id, "room_id": msg.room_id,
        "sender_id": msg.sender_id,
        "sender_name": sender.name if sender else "未知",
        "content": msg.content,
        "message_type": msg.message_type,
        "file_name": msg.file_name,
        "file_size": msg.file_size,
        "file_url": msg.file_url,
        "status": msg.status,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }

    if review_status != MessageStatus.blocked:
        # 直接发给房间所有在线成员，不依赖user_rooms
        members = ChatDao.get_room_members(db, request.room_id)
        for m in members:
            if m.user_id != user_id:
                await manager.send_to_user(m.user_id, {
                    "type": "new_message", "message": msg_data,
                })
    else:
        members = ChatDao.get_room_members(db, request.room_id)
        for m in members:
            if m.user_id != user_id:
                await manager.send_to_user(m.user_id, {
                    "type": "message_blocked", "message_id": msg.id, "room_id": request.room_id,
                })

    return Response(code=200, message="发送成功", data={
        "message": msg_data,
        "review_status": review_status,
        "risk_level": risk_level,
    })


@router.post("/rooms/{room_id}/employee-reply", response_model=Response)
async def employee_reply(room_id: int, req: EmployeeReplyRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """数字员工回复消息（以数字员工身份保存）"""
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")

    employee = DigitalEmployeeDao.get_by_id(db, req.employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="数字员工不存在")

    # 获取或创建数字员工的虚拟用户
    emp_user = db.query(User).filter(User.username == f"employee_{req.employee_id}").first()
    if not emp_user:
        emp_user = User(name=employee.name, username=f"employee_{req.employee_id}", hashed_password="virtual_no_login", role="user")
        db.add(emp_user)
        db.commit()
        db.refresh(emp_user)

    # 保存消息，sender_id 为数字员工虚拟用户
    msg = ChatDao.create_message(
        db, room_id, emp_user.id, req.content,
        "text", "normal", None, None,
    )

    msg_data = {
        "id": msg.id, "room_id": msg.room_id,
        "sender_id": emp_user.id,
        "sender_name": employee.name,
        "content": msg.content,
        "message_type": msg.message_type,
        "file_name": msg.file_name,
        "file_size": msg.file_size,
        "file_url": msg.file_url,
        "status": msg.status,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
        "is_digital_employee": True,
        "employee_id": req.employee_id,
    }

    # 通知群内其他成员
    members = ChatDao.get_room_members(db, room_id)
    for m in members:
        if m.user_id != emp_user.id and m.user_id != user_id:
            await manager.send_to_user(m.user_id, {
                "type": "new_message", "message": msg_data,
            })

    return Response(code=200, message="success", data={"message": msg_data})


@router.get("/rooms/{room_id}/messages", response_model=Response)
def get_messages(room_id: int, limit: int = 100, offset: int = 0,
                 user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    if not ChatDao.get_member(db, room_id, user_id):
        raise HTTPException(status_code=403, detail="你不是该房间成员")

    # 标记已读
    ChatDao.mark_messages_read(db, room_id, user_id)

    messages = ChatDao.get_room_messages(db, room_id, limit, offset)
    result = []
    for msg in messages:
        sender = UserDao.get_user_by_id(db, msg.sender_id)
        # 识别数字员工消息
        is_digital_employee = sender and sender.username and sender.username.startswith("employee_")
        employee_id = None
        if is_digital_employee:
            try:
                employee_id = int(sender.username.replace("employee_", ""))
            except (ValueError, AttributeError):
                pass
        result.append({
            "id": msg.id, "room_id": msg.room_id,
            "sender_id": msg.sender_id,
            "sender_name": sender.name if sender else "未知",
            "content": msg.content,
            "message_type": msg.message_type,
            "file_name": msg.file_name,
            "file_size": msg.file_size,
            "file_url": msg.file_url,
            "status": msg.status,
            "risk_level": msg.risk_level,
            "risk_reason": msg.risk_reason,
            "created_at": msg.created_at.isoformat() if msg.created_at else None,
            "is_digital_employee": is_digital_employee,
            "employee_id": employee_id,
        })
    return Response(code=200, message="success", data={"messages": result, "total": len(result)})


@router.get("/messages/search", response_model=Response)
def search_messages(keyword: str, limit: int = 20,
                    user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    messages = ChatDao.search_messages(db, user_id, keyword, limit)
    result = []
    for msg in messages:
        sender = UserDao.get_user_by_id(db, msg.sender_id)
        room = ChatDao.get_room(db, msg.room_id)
        result.append({
            "id": msg.id, "room_id": msg.room_id,
            "room_name": room.name if room else "私聊",
            "sender_id": msg.sender_id,
            "sender_name": sender.name if sender else "未知",
            "content": msg.content,
            "message_type": msg.message_type,
            "created_at": msg.created_at.isoformat() if msg.created_at else None,
        })
    return Response(code=200, message="success", data={"messages": result})


# ============ 用户搜索 ============
@router.get("/users", response_model=Response)
def get_all_users(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    users = db.query(User).filter(User.id != user_id).all()
    result = []
    for u in users:
        is_friend = db.query(Friendship).filter(
            Friendship.user_id == user_id,
            Friendship.friend_id == u.id,
            Friendship.status == "normal"
        ).first() is not None
        result.append({
            "id": u.id, "name": u.name, "username": u.username,
            "is_friend": is_friend,
        })
    return Response(code=200, message="success", data={"users": result})


@router.get("/users/search", response_model=Response)
def search_users(keyword: str = Query("", description="搜索关键词（账号或姓名）"),
                 user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """按账号或姓名搜索用户"""
    if not keyword.strip():
        # 无关键词时返回所有用户
        users = db.query(User).filter(User.id != user_id).all()
    else:
        kw = f"%{keyword}%"
        users = db.query(User).filter(
            (User.username.like(kw)) | (User.name.like(kw)),
            User.id != user_id
        ).limit(20).all()

    result = []
    for u in users:
        is_friend = db.query(Friendship).filter(
            Friendship.user_id == user_id,
            Friendship.friend_id == u.id,
            Friendship.status == "normal"
        ).first() is not None
        result.append({
            "id": u.id, "name": u.name, "username": u.username,
            "is_friend": is_friend,
        })
    return Response(code=200, message="success", data={"users": result})


# ============ 好友API ============
@router.post("/friends/request", response_model=Response)
async def send_friend_request(request: SendFriendRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    if request.to_user_id == user_id:
        raise HTTPException(status_code=400, detail="不能添加自己为好友")

    target = UserDao.get_user_by_id(db, request.to_user_id)
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")

    fr = ChatDao.send_friend_request(db, user_id, request.to_user_id, request.message)
    if fr is None:
        raise HTTPException(status_code=400, detail="已经是好友或已有待处理的请求")

    await manager.send_to_user(request.to_user_id, {
        "type": "friend_request",
        "from_user_id": user_id,
        "from_user_name": UserDao.get_user_by_id(db, user_id).name,
        "message": request.message,
    })

    return Response(code=200, message="好友请求已发送")


@router.get("/friends/requests", response_model=Response)
def get_friend_requests(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    requests = ChatDao.get_pending_friend_requests(db, user_id)
    result = []
    for fr in requests:
        from_u = UserDao.get_user_by_id(db, fr.from_user_id)
        result.append({
            "id": fr.id,
            "from_user_id": fr.from_user_id,
            "from_user_name": from_u.name if from_u else "未知",
            "from_user_username": from_u.username if from_u else "",
            "message": fr.message,
            "created_at": fr.created_at.isoformat() if fr.created_at else None,
        })
    return Response(code=200, message="success", data={"requests": result, "count": len(result)})


@router.post("/friends/request/handle", response_model=Response)
async def handle_friend_request(request: HandleFriendRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    fr = ChatDao.handle_friend_request(db, request.request_id, user_id, request.action)
    if not fr:
        raise HTTPException(status_code=400, detail="请求不存在或已处理")

    if request.action == "accept":
        await manager.send_to_user(fr.from_user_id, {
            "type": "friend_request_accepted",
            "to_user_id": user_id,
            "to_user_name": UserDao.get_user_by_id(db, user_id).name,
        })
        return Response(code=200, message="已同意好友请求")
    else:
        await manager.send_to_user(fr.from_user_id, {
            "type": "friend_request_rejected",
            "to_user_id": user_id,
        })
        return Response(code=200, message="已拒绝好友请求")


@router.get("/friends", response_model=Response)
def get_friends(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    friendships = ChatDao.get_friends(db, user_id)
    result = []
    for f in friendships:
        friend = UserDao.get_user_by_id(db, f.friend_id)
        is_online = manager.is_online(f.friend_id)
        result.append({
            "id": f.id,
            "friend_id": f.friend_id,
            "friend_name": friend.name if friend else "未知",
            "friend_username": friend.username if friend else "",
            "remark": f.remark,
            "is_online": is_online,
            "created_at": f.created_at.isoformat() if f.created_at else None,
        })
    return Response(code=200, message="success", data={"friends": result})


@router.delete("/friends/{friend_id}", response_model=Response)
def delete_friend(friend_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    ChatDao.delete_friend(db, user_id, friend_id)
    return Response(code=200, message="已删除好友")


# ============ 群管理API ============
@router.post("/rooms/{room_id}/members/{member_id}/role", response_model=Response)
async def set_member_role(room_id: int, member_id: int, role: str = Query(..., description="owner/admin/member"),
                    user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """设置成员角色（仅群主）"""
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    owner = ChatDao.get_member(db, room_id, user_id)
    if not owner or owner.role != MemberRole.owner:
        raise HTTPException(status_code=403, detail="只有群主可以设置角色")

    member = ChatDao.get_member(db, room_id, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")

    member.role = role
    db.commit()

    u = UserDao.get_user_by_id(db, member_id)
    members = ChatDao.get_room_members(db, room_id)
    for m in members:
        await manager.send_to_user(m.user_id, {
            "type": "member_role_changed",
            "room_id": room_id,
            "user_id": member_id,
            "user_name": u.name if u else "未知",
            "role": role,
        })

    return Response(code=200, message="角色设置成功")


@router.post("/rooms/{room_id}/members/{member_id}/kick", response_model=Response)
async def kick_member(room_id: int, member_id: int,
                user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """踢出成员（群主或管理员）"""
    room = ChatDao.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="房间不存在")
    operator = ChatDao.get_member(db, room_id, user_id)
    if not operator or operator.role not in [MemberRole.owner, MemberRole.admin]:
        raise HTTPException(status_code=403, detail="权限不足")

    target = ChatDao.get_member(db, room_id, member_id)
    if not target:
        raise HTTPException(status_code=404, detail="成员不存在")
    if target.role == MemberRole.owner:
        raise HTTPException(status_code=400, detail="不能踢出群主")

    ChatDao.remove_member(db, room_id, member_id)
    manager.leave_room(member_id, room_id)

    u = UserDao.get_user_by_id(db, member_id)
    members = ChatDao.get_room_members(db, room_id)
    for m in members:
        await manager.send_to_user(m.user_id, {
            "type": "member_kicked",
            "room_id": room_id,
            "user_id": member_id,
            "user_name": u.name if u else "未知",
        })
    await manager.send_to_user(member_id, {
        "type": "kicked_from_room",
        "room_id": room_id,
        "room_name": room.name,
    })

    return Response(code=200, message="已踢出成员")


# ============ 文件上传 ============
@router.post("/upload", response_model=Response)
async def upload_file(file: UploadFile = File(...), user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    """文件上传 - 基于SHA256哈希去重，避免重复存储"""
    MAX_SIZE = 50 * 1024 * 1024
    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="文件大小不能超过50MB")

    # 计算文件哈希
    file_hash = hashlib.sha256(content).hexdigest()
    ext = os.path.splitext(file.filename)[1] if file.filename else ""
    file_type = file.content_type or ""
    file_size = len(content)

    # 查询是否已存在相同哈希的文件
    existing = db.query(ChatFile).filter(ChatFile.file_hash == file_hash).first()
    if existing:
        # 命中去重：引用次数+1，不重复存储物理文件
        existing.ref_count = (existing.ref_count or 0) + 1
        db.commit()
        file_url = f"/api/chat/uploads/{existing.storage_name}"
        return Response(code=200, message="上传成功（命中去重）", data={
            "url": file_url,
            "filename": file.filename,
            "size": file_size,
            "file_id": existing.id,
            "deduplicated": True,
        })

    # 新文件：写入磁盘 + 记录到 chat_files 表
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as f:
        f.write(content)

    chat_file = ChatFile(
        file_hash=file_hash,
        file_name=file.filename or unique_name,
        file_size=file_size,
        file_type=file_type,
        file_ext=ext,
        storage_path=UPLOAD_DIR,
        storage_name=unique_name,
        ref_count=1,
        uploaded_by=user_id,
    )
    db.add(chat_file)
    db.commit()
    db.refresh(chat_file)

    file_url = f"/api/chat/uploads/{unique_name}"
    return Response(code=200, message="上传成功", data={
        "url": file_url,
        "filename": file.filename,
        "size": file_size,
        "file_id": chat_file.id,
        "deduplicated": False,
    })


@router.get("/uploads/{filename}")
def get_uploaded_file(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    from fastapi.responses import FileResponse
    return FileResponse(file_path, filename=filename)
