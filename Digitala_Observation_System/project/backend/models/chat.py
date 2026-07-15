from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
import enum


class RoomType(str, enum.Enum):
    private = "private"   # 单聊
    group = "group"       # 群聊


class MemberRole(str, enum.Enum):
    owner = "owner"       # 群主
    admin = "admin"       # 管理员
    member = "member"     # 普通成员


class MessageStatus(str, enum.Enum):
    normal = "normal"           # 正常显示
    pending_review = "pending_review"   # 待审核
    blocked = "blocked"         # 已屏蔽


class FriendRequestStatus(str, enum.Enum):
    pending = "pending"     # 待处理
    accepted = "accepted"   # 已同意
    rejected = "rejected"   # 已拒绝


class FriendshipStatus(str, enum.Enum):
    normal = "normal"       # 正常好友
    blocked = "blocked"     # 已拉黑


class RoomStatus(str, enum.Enum):
    """群组状态"""
    active = "active"           # 正常
    restricted = "restricted"   # 管控中（仅允许查看，禁止发言）
    banned = "banned"           # 封禁（不可访问）
    dissolved = "dissolved"     # 已解散


class ChatRoom(Base):
    __tablename__ = "chat_rooms"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=True, comment="群组名称（单聊为None）")
    room_type = Column(Enum(RoomType), nullable=False, comment="房间类型")
    avatar = Column(String(500), nullable=True, comment="群组头像")
    description = Column(Text, nullable=True, comment="群组描述")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False, comment="创建者")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    # 群管理新增字段
    status = Column(Enum(RoomStatus), default=RoomStatus.active, nullable=False, comment="群组状态")
    ban_until = Column(DateTime, nullable=True, comment="封禁截止时间（None为永久）")
    ban_reason = Column(String(500), nullable=True, comment="封禁/管控原因")
    announcement = Column(Text, nullable=True, comment="系统群公告")
    announcement_at = Column(DateTime, nullable=True, comment="公告发布时间")

    members = relationship("ChatRoomMember", back_populates="room", cascade="all, delete-orphan")
    messages = relationship("ChatMessage", back_populates="room", cascade="all, delete-orphan")


class ChatRoomMember(Base):
    __tablename__ = "chat_room_members"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("chat_rooms.id"), nullable=False, comment="房间ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    role = Column(Enum(MemberRole), default=MemberRole.member, nullable=False, comment="成员角色")
    is_digital_employee = Column(Boolean, default=False, comment="是否为数字员工")
    employee_id = Column(Integer, nullable=True, comment="数字员工ID（关联digital_employees表）")
    joined_at = Column(DateTime, server_default=func.now(), comment="加入时间")

    room = relationship("ChatRoom", back_populates="members")
    user = relationship("User")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("chat_rooms.id"), nullable=False, comment="房间ID")
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="发送者ID")
    content = Column(Text, nullable=False, comment="消息内容")
    message_type = Column(String(20), default="text", comment="消息类型：text/image/file/emoji")
    file_name = Column(String(500), nullable=True, comment="文件名（文件类型消息）")
    file_size = Column(Integer, nullable=True, comment="文件大小（字节）")
    file_url = Column(String(1000), nullable=True, comment="文件URL")
    status = Column(Enum(MessageStatus), default=MessageStatus.normal, nullable=False, comment="消息状态")
    risk_level = Column(String(20), nullable=True, comment="风险等级：low/medium/high")
    risk_reason = Column(Text, nullable=True, comment="风控原因")
    created_at = Column(DateTime, server_default=func.now(), comment="发送时间")

    room = relationship("ChatRoom", back_populates="messages")
    sender = relationship("User")


class ChatFile(Base):
    """聊天文件去重存储表 - 集中管理所有上传的文件，按hash去重"""
    __tablename__ = "chat_files"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    file_hash = Column(String(64), unique=True, index=True, nullable=False, comment="文件SHA256哈希值")
    file_name = Column(String(500), nullable=False, comment="原始文件名")
    file_size = Column(Integer, nullable=False, comment="文件大小（字节）")
    file_type = Column(String(200), nullable=True, comment="文件MIME类型")
    file_ext = Column(String(20), nullable=True, comment="文件扩展名")
    storage_path = Column(String(1000), nullable=False, comment="存储路径（相对路径）")
    storage_name = Column(String(200), nullable=False, comment="存储文件名")
    ref_count = Column(Integer, default=1, nullable=False, comment="引用次数（被多少消息引用）")
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False, comment="上传者ID")
    created_at = Column(DateTime, server_default=func.now(), comment="上传时间")

    uploader = relationship("User")


class MessageRead(Base):
    __tablename__ = "message_reads"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("chat_rooms.id"), nullable=False, comment="房间ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    last_read_message_id = Column(Integer, ForeignKey("chat_messages.id"), nullable=True, comment="最后已读消息ID")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    room = relationship("ChatRoom")
    user = relationship("User")


class FriendRequest(Base):
    __tablename__ = "friend_requests"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="发起人ID")
    to_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="接收人ID")
    message = Column(String(500), nullable=True, comment="验证消息")
    status = Column(Enum(FriendRequestStatus), default=FriendRequestStatus.pending, nullable=False, comment="状态")
    created_at = Column(DateTime, server_default=func.now(), comment="发起时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="处理时间")

    from_user = relationship("User", foreign_keys=[from_user_id])
    to_user = relationship("User", foreign_keys=[to_user_id])


class Friendship(Base):
    __tablename__ = "friendships"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    friend_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="好友ID")
    status = Column(Enum(FriendshipStatus), default=FriendshipStatus.normal, nullable=False, comment="关系状态")
    remark = Column(String(100), nullable=True, comment="备注名")
    created_at = Column(DateTime, server_default=func.now(), comment="成为好友时间")

    user = relationship("User", foreign_keys=[user_id])
    friend = relationship("User", foreign_keys=[friend_id])
