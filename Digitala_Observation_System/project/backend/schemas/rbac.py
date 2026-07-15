from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============ 权限 ============
class PermissionInfo(BaseModel):
    id: int
    name: str
    code: str
    menu: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PermissionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="权限名称")
    code: str = Field(..., min_length=1, max_length=100, description="权限编码")
    menu: str = Field(..., min_length=1, max_length=50, description="所属菜单")
    description: Optional[str] = Field(None, max_length=200, description="权限说明")


class PermissionUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100, description="权限名称")
    code: Optional[str] = Field(None, max_length=100, description="权限编码")
    menu: Optional[str] = Field(None, max_length=50, description="所属菜单")
    description: Optional[str] = Field(None, max_length=200, description="权限说明")


# ============ 角色 ============
class RoleInfo(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str] = None
    level: int = 1
    is_system: bool = False
    permissions: List[PermissionInfo] = []
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RoleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="角色名称")
    code: str = Field(..., min_length=1, max_length=50, description="角色编码")
    description: Optional[str] = Field(None, max_length=200, description="角色描述")
    level: int = Field(1, ge=1, le=4, description="权限等级1-4")
    permission_ids: List[int] = Field(default=[], description="权限ID列表")


class RoleUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=50, description="角色名称")
    description: Optional[str] = Field(None, max_length=200, description="角色描述")
    level: Optional[int] = Field(None, ge=1, le=4, description="权限等级1-4")
    permission_ids: Optional[List[int]] = Field(None, description="权限ID列表")


# ============ 用户管理 ============
class AdminUserInfo(BaseModel):
    id: int
    name: str
    username: str
    role: str
    roles: List[RoleInfo] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AdminUserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="姓名")
    username: str = Field(..., min_length=3, max_length=50, description="账号")
    password: str = Field(..., min_length=6, description="密码")
    role: str = Field("user", description="系统角色")
    role_ids: List[int] = Field(default=[], description="RBAC角色ID列表")


class AdminUserUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100, description="姓名")
    password: Optional[str] = Field(None, min_length=6, description="密码")
    role: Optional[str] = Field(None, description="系统角色")
    role_ids: Optional[List[int]] = Field(None, description="RBAC角色ID列表")


class PaginatedResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None
