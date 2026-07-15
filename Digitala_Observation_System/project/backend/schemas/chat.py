from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============ 聊天室相关 ============
class ChatRoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, description="群组名称")
    description: Optional[str] = Field(None, description="群组描述")
    member_ids: List[int] = Field(default=[], description="初始成员ID列表")
    employee_ids: Optional[List[int]] = Field(default=[], description="数字员工ID列表")


class ChatRoomResponse(BaseModel):
    id: int
    name: Optional[str]
    room_type: str
    avatar: Optional[str]
    description: Optional[str]
    created_by: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    member_count: int = 0
    last_message: Optional[str] = None
    last_message_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatRoomMemberResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    role: str
    joined_at: Optional[datetime]

    class Config:
        from_attributes = True


# ============ 消息相关 ============
class SendMessageRequest(BaseModel):
    room_id: int = Field(..., description="房间ID")
    content: str = Field(..., min_length=1, description="消息内容")
    message_type: str = Field(default="text", description="消息类型：text/emoji/image/file")
    file_name: Optional[str] = Field(None, description="文件名")
    file_size: Optional[int] = Field(None, description="文件大小")
    file_url: Optional[str] = Field(None, description="文件URL")


class EmployeeReplyRequest(BaseModel):
    employee_id: int = Field(..., description="数字员工ID")
    content: str = Field(..., min_length=1, description="消息内容")


class ChatMessageResponse(BaseModel):
    id: int
    room_id: int
    sender_id: int
    sender_name: str
    content: str
    message_type: str
    file_name: Optional[str]
    file_size: Optional[int]
    file_url: Optional[str]
    status: str
    risk_level: Optional[str]
    risk_reason: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


# ============ 群操作 ============
class JoinRoomRequest(BaseModel):
    room_id: int = Field(..., description="房间ID")


class LeaveRoomRequest(BaseModel):
    room_id: int = Field(..., description="房间ID")


class UpdateRoomRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="群组名称")
    description: Optional[str] = Field(None, description="群组描述")


# ============ 好友相关 ============
class SendFriendRequest(BaseModel):
    to_user_id: int = Field(..., description="目标用户ID")
    message: Optional[str] = Field(None, max_length=500, description="验证消息")


class HandleFriendRequest(BaseModel):
    request_id: int = Field(..., description="好友请求ID")
    action: str = Field(..., description="操作：accept/reject")


class FriendResponse(BaseModel):
    id: int
    friend_id: int
    friend_name: str
    friend_username: str
    remark: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class FriendRequestResponse(BaseModel):
    id: int
    from_user_id: int
    from_user_name: str
    from_user_username: str
    to_user_id: int
    to_user_name: str
    to_user_username: str
    message: Optional[str]
    status: str
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


# ============ 文件上传 ============
class FileUploadResponse(BaseModel):
    url: str
    filename: str
    size: int


# ============ 通用响应 ============
class Response(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None
