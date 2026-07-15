from sqlalchemy.orm import Session
from models.chat import (
    ChatRoom, ChatRoomMember, ChatMessage, MessageRead,
    FriendRequest, Friendship,
    RoomType, MemberRole, MessageStatus,
    FriendRequestStatus, FriendshipStatus
)
from models.user import User


class ChatDao:
    # ============ 聊天室操作 ============
    @staticmethod
    def create_room(db: Session, name: str, room_type: str, created_by: int, description: str = None) -> ChatRoom:
        room = ChatRoom(
            name=name,
            room_type=room_type,
            created_by=created_by,
            description=description
        )
        db.add(room)
        db.commit()
        db.refresh(room)
        return room

    @staticmethod
    def get_room(db: Session, room_id: int) -> ChatRoom:
        return db.query(ChatRoom).filter(ChatRoom.id == room_id).first()

    @staticmethod
    def get_user_rooms(db: Session, user_id: int) -> list:
        """获取用户所有聊天室"""
        room_ids = [m.room_id for m in db.query(ChatRoomMember.room_id).filter(
            ChatRoomMember.user_id == user_id
        ).all()]
        if not room_ids:
            return []
        return db.query(ChatRoom).filter(ChatRoom.id.in_(room_ids)).order_by(ChatRoom.updated_at.desc()).all()

    @staticmethod
    def update_room(db: Session, room: ChatRoom, name: str = None, description: str = None) -> ChatRoom:
        if name is not None:
            room.name = name
        if description is not None:
            room.description = description
        db.commit()
        db.refresh(room)
        return room

    @staticmethod
    def delete_room(db: Session, room: ChatRoom):
        db.delete(room)
        db.commit()

    # ============ 成员操作 ============
    @staticmethod
    def add_member(db: Session, room_id: int, user_id: int, role: str = "member", is_digital_employee: bool = False, employee_id: int = None) -> ChatRoomMember:
        member = ChatRoomMember(room_id=room_id, user_id=user_id, role=role, is_digital_employee=is_digital_employee, employee_id=employee_id)
        db.add(member)
        db.commit()
        db.refresh(member)
        return member

    @staticmethod
    def remove_member(db: Session, room_id: int, user_id: int):
        member = db.query(ChatRoomMember).filter(
            ChatRoomMember.room_id == room_id,
            ChatRoomMember.user_id == user_id
        ).first()
        if member:
            db.delete(member)
            db.commit()

    @staticmethod
    def get_member(db: Session, room_id: int, user_id: int) -> ChatRoomMember:
        return db.query(ChatRoomMember).filter(
            ChatRoomMember.room_id == room_id,
            ChatRoomMember.user_id == user_id
        ).first()

    @staticmethod
    def get_room_members(db: Session, room_id: int) -> list:
        return db.query(ChatRoomMember).filter(ChatRoomMember.room_id == room_id).all()

    @staticmethod
    def get_member_count(db: Session, room_id: int) -> int:
        return db.query(ChatRoomMember).filter(ChatRoomMember.room_id == room_id).count()

    # ============ 消息操作 ============
    @staticmethod
    def create_message(db: Session, room_id: int, sender_id: int, content: str,
                       message_type: str = "text", status: str = "normal",
                       risk_level: str = None, risk_reason: str = None,
                       file_name: str = None, file_size: int = None, file_url: str = None) -> ChatMessage:
        msg = ChatMessage(
            room_id=room_id,
            sender_id=sender_id,
            content=content,
            message_type=message_type,
            status=status,
            risk_level=risk_level,
            risk_reason=risk_reason,
            file_name=file_name,
            file_size=file_size,
            file_url=file_url
        )
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return msg

    @staticmethod
    def get_room_messages(db: Session, room_id: int, limit: int = 50, offset: int = 0) -> list:
        """获取房间消息历史，按时间正序"""
        return db.query(ChatMessage).filter(
            ChatMessage.room_id == room_id,
            ChatMessage.status != MessageStatus.blocked
        ).order_by(ChatMessage.created_at.desc()).limit(limit).offset(offset).all()

    @staticmethod
    def get_blocked_messages(db: Session, limit: int = 50, offset: int = 0) -> list:
        """获取被屏蔽的消息（用于后台审核）"""
        return db.query(ChatMessage).filter(
            ChatMessage.status == MessageStatus.blocked
        ).order_by(ChatMessage.created_at.desc()).limit(limit).offset(offset).all()

    @staticmethod
    def get_last_message(db: Session, room_id: int) -> ChatMessage:
        """获取房间最后一条消息"""
        return db.query(ChatMessage).filter(
            ChatMessage.room_id == room_id
        ).order_by(ChatMessage.created_at.desc()).first()

    @staticmethod
    def search_messages(db: Session, user_id: int, keyword: str, limit: int = 20) -> list:
        """搜索用户参与房间的消息"""
        room_ids = [m.room_id for m in db.query(ChatRoomMember.room_id).filter(
            ChatRoomMember.user_id == user_id
        ).all()]
        if not room_ids:
            return []
        return db.query(ChatMessage).filter(
            ChatMessage.room_id.in_(room_ids),
            ChatMessage.content.like(f"%{keyword}%"),
            ChatMessage.status != MessageStatus.blocked
        ).order_by(ChatMessage.created_at.desc()).limit(limit).all()

    # ============ 好友操作 ============
    @staticmethod
    def send_friend_request(db: Session, from_user_id: int, to_user_id: int, message: str = None) -> FriendRequest:
        """发送好友请求"""
        # 检查是否已经是好友
        existing_friendship = db.query(Friendship).filter(
            ((Friendship.user_id == from_user_id) & (Friendship.friend_id == to_user_id)) |
            ((Friendship.user_id == to_user_id) & (Friendship.friend_id == from_user_id))
        ).first()
        if existing_friendship:
            return None

        # 检查是否已有待处理的请求
        existing_request = db.query(FriendRequest).filter(
            ((FriendRequest.from_user_id == from_user_id) & (FriendRequest.to_user_id == to_user_id)) |
            ((FriendRequest.from_user_id == to_user_id) & (FriendRequest.to_user_id == from_user_id))
        ).filter(FriendRequest.status == FriendRequestStatus.pending).first()
        if existing_request:
            return None

        request = FriendRequest(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            message=message
        )
        db.add(request)
        db.commit()
        db.refresh(request)
        return request

    @staticmethod
    def get_pending_friend_requests(db: Session, user_id: int) -> list:
        """获取待处理的好友请求"""
        return db.query(FriendRequest).filter(
            FriendRequest.to_user_id == user_id,
            FriendRequest.status == FriendRequestStatus.pending
        ).order_by(FriendRequest.created_at.desc()).all()

    @staticmethod
    def get_all_friend_requests(db: Session, user_id: int) -> list:
        """获取所有好友请求（包括已处理的）"""
        return db.query(FriendRequest).filter(
            (FriendRequest.from_user_id == user_id) | (FriendRequest.to_user_id == user_id)
        ).order_by(FriendRequest.created_at.desc()).all()

    @staticmethod
    def handle_friend_request(db: Session, request_id: int, user_id: int, action: str) -> FriendRequest:
        """处理好友请求"""
        request = db.query(FriendRequest).filter(
            FriendRequest.id == request_id,
            FriendRequest.to_user_id == user_id,
            FriendRequest.status == FriendRequestStatus.pending
        ).first()
        if not request:
            return None

        if action == "accept":
            request.status = FriendRequestStatus.accepted
            # 创建双向好友关系
            db.add(Friendship(user_id=request.from_user_id, friend_id=request.to_user_id))
            db.add(Friendship(user_id=request.to_user_id, friend_id=request.from_user_id))
        else:
            request.status = FriendRequestStatus.rejected

        db.commit()
        db.refresh(request)
        return request

    @staticmethod
    def get_friends(db: Session, user_id: int) -> list:
        """获取好友列表"""
        friendships = db.query(Friendship).filter(
            Friendship.user_id == user_id,
            Friendship.status == FriendshipStatus.normal
        ).all()
        return friendships

    @staticmethod
    def delete_friend(db: Session, user_id: int, friend_id: int):
        """删除好友"""
        db.query(Friendship).filter(
            ((Friendship.user_id == user_id) & (Friendship.friend_id == friend_id)) |
            ((Friendship.user_id == friend_id) & (Friendship.friend_id == user_id))
        ).delete()
        db.commit()

    @staticmethod
    def search_users(db: Session, keyword: str, exclude_user_id: int = None, limit: int = 20) -> list:
        """搜索用户"""
        query = db.query(User).filter(
            (User.name.like(f"%{keyword}%")) | (User.username.like(f"%{keyword}%"))
        )
        if exclude_user_id:
            query = query.filter(User.id != exclude_user_id)
        return query.limit(limit).all()

    # ============ 未读消息操作 ============
    @staticmethod
    def get_unread_count(db: Session, room_id: int, user_id: int) -> int:
        """获取用户在房间的未读消息数"""
        read_record = db.query(MessageRead).filter(
            MessageRead.room_id == room_id,
            MessageRead.user_id == user_id
        ).first()

        if not read_record:
            # 从未读过，获取所有消息数（排除自己发送的）
            return db.query(ChatMessage).filter(
                ChatMessage.room_id == room_id,
                ChatMessage.sender_id != user_id,
                ChatMessage.status != MessageStatus.blocked
            ).count()

        # 获取最后已读消息之后的消息数
        return db.query(ChatMessage).filter(
            ChatMessage.room_id == room_id,
            ChatMessage.id > read_record.last_read_message_id,
            ChatMessage.sender_id != user_id,
            ChatMessage.status != MessageStatus.blocked
        ).count()

    @staticmethod
    def get_unread_messages(db: Session, room_id: int, user_id: int, limit: int = 100) -> list:
        """获取未读消息"""
        read_record = db.query(MessageRead).filter(
            MessageRead.room_id == room_id,
            MessageRead.user_id == user_id
        ).first()

        query = db.query(ChatMessage).filter(
            ChatMessage.room_id == room_id,
            ChatMessage.sender_id != user_id,
            ChatMessage.status != MessageStatus.blocked
        )

        if read_record and read_record.last_read_message_id:
            query = query.filter(ChatMessage.id > read_record.last_read_message_id)

        return query.order_by(ChatMessage.created_at.asc()).limit(limit).all()

    @staticmethod
    def mark_messages_read(db: Session, room_id: int, user_id: int):
        """标记房间消息为已读"""
        # 获取房间最后一条消息
        last_msg = db.query(ChatMessage).filter(
            ChatMessage.room_id == room_id
        ).order_by(ChatMessage.id.desc()).first()

        if not last_msg:
            return

        # 更新或创建已读记录
        read_record = db.query(MessageRead).filter(
            MessageRead.room_id == room_id,
            MessageRead.user_id == user_id
        ).first()

        if read_record:
            read_record.last_read_message_id = last_msg.id
        else:
            read_record = MessageRead(
                room_id=room_id,
                user_id=user_id,
                last_read_message_id=last_msg.id
            )
            db.add(read_record)

        db.commit()
