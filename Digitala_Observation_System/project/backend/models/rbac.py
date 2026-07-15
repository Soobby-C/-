from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base


# 角色-权限关联表（多对多）
role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('role_id', Integer, ForeignKey('rbac_roles.id', ondelete='CASCADE'), nullable=False),
    Column('permission_id', Integer, ForeignKey('rbac_permissions.id', ondelete='CASCADE'), nullable=False),
)


# 用户-角色关联表（多对多）
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
    Column('role_id', Integer, ForeignKey('rbac_roles.id', ondelete='CASCADE'), nullable=False),
)


class RbacRole(Base):
    __tablename__ = "rbac_roles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False, comment="角色名称")
    code = Column(String(50), unique=True, nullable=False, comment="角色编码")
    description = Column(String(200), nullable=True, comment="角色描述")
    level = Column(Integer, default=1, comment="权限等级 1-4")
    is_system = Column(Boolean, default=False, comment="是否系统内置角色")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    permissions = relationship("RbacPermission", secondary=role_permissions, back_populates="roles", lazy="joined")
    users = relationship("User", secondary=user_roles, back_populates="rbac_roles", lazy="joined")


class RbacPermission(Base):
    __tablename__ = "rbac_permissions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="权限名称")
    code = Column(String(100), unique=True, nullable=False, comment="权限编码")
    menu = Column(String(50), nullable=False, comment="所属菜单")
    description = Column(String(200), nullable=True, comment="权限说明")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")

    roles = relationship("RbacRole", secondary=role_permissions, back_populates="permissions", lazy="joined")
