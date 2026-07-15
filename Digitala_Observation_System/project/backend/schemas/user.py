from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ============ 用户登录 ============
class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, description="账号")
    password: str = Field(..., min_length=1, description="密码")


# ============ 用户注册 ============
class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="姓名")
    username: str = Field(..., min_length=3, max_length=50, description="账号")
    password: str = Field(..., min_length=6, description="密码")


# ============ Token ============
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ============ 用户信息 ============
class UserInfo(BaseModel):
    id: int
    name: str
    username: str
    role: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============ 通用响应 ============
class Response(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None
