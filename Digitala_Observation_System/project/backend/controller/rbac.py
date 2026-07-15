from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from core.database import get_db
from core.security import get_current_admin_user
from dao.rbac_dao import RbacDao, AdminUserDao
from schemas.rbac import (
    RoleCreate, RoleUpdate, RoleInfo,
    PermissionCreate, PermissionUpdate, PermissionInfo,
    AdminUserCreate, AdminUserUpdate, AdminUserInfo,
)
from schemas.user import Response
from models.user import User

router = APIRouter(prefix="/api/admin/rbac", tags=["RBAC"])


# ==================== 用户管理 ====================

@router.get("/users", response_model=Response)
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    result = AdminUserDao.get_users_paginated(db, page, page_size, search, role)
    items = []
    for u in result["items"]:
        items.append({
            "id": u.id,
            "name": u.name,
            "username": u.username,
            "role": u.role,
            "roles": [{"id": r.id, "name": r.name, "code": r.code} for r in u.rbac_roles],
            "created_at": u.created_at.isoformat() if u.created_at else None,
            "updated_at": u.updated_at.isoformat() if u.updated_at else None,
        })
    return Response(code=200, message="success", data={
        "items": items,
        "total": result["total"],
        "page": result["page"],
        "page_size": result["page_size"],
        "total_pages": result["total_pages"],
    })


@router.post("/users", response_model=Response)
def create_user(
    req: AdminUserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    from dao.user_dao import UserDao
    existing = UserDao.get_user_by_username(db, req.username)
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = AdminUserDao.create_user(db, req.name, req.username, req.password,
                                     req.role, req.role_ids)
    return Response(code=200, message="创建成功", data={"user_id": user.id})


@router.put("/users/{user_id}", response_model=Response)
def update_user(
    user_id: int,
    req: AdminUserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    from dao.user_dao import UserDao
    user = UserDao.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    kwargs = req.dict(exclude_unset=True)
    user = AdminUserDao.update_user(db, user, **kwargs)
    return Response(code=200, message="更新成功", data={"user_id": user.id})


@router.delete("/users/{user_id}", response_model=Response)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能删除自己")
    success = AdminUserDao.delete_user(db, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    return Response(code=200, message="删除成功")


# ==================== 角色管理 ====================

@router.get("/roles", response_model=Response)
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    roles = RbacDao.get_roles(db, limit=100)
    items = []
    for r in roles:
        user_count = RbacDao.get_role_user_count(db, r.id)
        items.append({
            "id": r.id,
            "name": r.name,
            "code": r.code,
            "description": r.description,
            "level": r.level,
            "is_system": r.is_system,
            "user_count": user_count,
            "permissions": [{"id": p.id, "name": p.name, "code": p.code, "menu": p.menu} for p in r.permissions],
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.post("/roles", response_model=Response)
def create_role(
    req: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    existing = RbacDao.get_role_by_code(db, req.code)
    if existing:
        raise HTTPException(status_code=400, detail="角色编码已存在")
    role = RbacDao.create_role(db, req.name, req.code, req.description, req.level)
    if req.permission_ids:
        RbacDao.set_role_permissions(db, role.id, req.permission_ids)
    return Response(code=200, message="创建成功", data={"role_id": role.id})


@router.put("/roles/{role_id}", response_model=Response)
def update_role(
    role_id: int,
    req: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    role = RbacDao.get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    kwargs = {}
    if req.name is not None:
        kwargs['name'] = req.name
    if req.description is not None:
        kwargs['description'] = req.description
    if req.level is not None:
        kwargs['level'] = req.level
    if kwargs:
        RbacDao.update_role(db, role, **kwargs)
    if req.permission_ids is not None:
        RbacDao.set_role_permissions(db, role_id, req.permission_ids)
    return Response(code=200, message="更新成功")


@router.delete("/roles/{role_id}", response_model=Response)
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    success = RbacDao.delete_role(db, role_id)
    if not success:
        raise HTTPException(status_code=400, detail="角色不存在或为系统内置角色，不可删除")
    return Response(code=200, message="删除成功")


# ==================== 权限管理 ====================

@router.get("/permissions", response_model=Response)
def list_permissions(
    menu: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    if menu:
        perms = RbacDao.get_permissions_by_menu(db, menu)
    else:
        perms = RbacDao.get_permissions(db, limit=200)
    items = []
    for p in perms:
        items.append({
            "id": p.id,
            "name": p.name,
            "code": p.code,
            "menu": p.menu,
            "description": p.description,
            "role_count": len(p.roles) if p.roles else 0,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        })
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.post("/permissions", response_model=Response)
def create_permission(
    req: PermissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    perm = RbacDao.create_permission(db, req.name, req.code, req.menu, req.description)
    return Response(code=200, message="创建成功", data={"permission_id": perm.id})


@router.put("/permissions/{perm_id}", response_model=Response)
def update_permission(
    perm_id: int,
    req: PermissionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    perm = RbacDao.get_permission_by_id(db, perm_id)
    if not perm:
        raise HTTPException(status_code=404, detail="权限不存在")
    kwargs = req.dict(exclude_unset=True)
    RbacDao.update_permission(db, perm, **kwargs)
    return Response(code=200, message="更新成功")


@router.delete("/permissions/{perm_id}", response_model=Response)
def delete_permission(
    perm_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    success = RbacDao.delete_permission(db, perm_id)
    if not success:
        raise HTTPException(status_code=404, detail="权限不存在")
    return Response(code=200, message="删除成功")


# ==================== 权限菜单分组 ====================

@router.get("/permissions/menus", response_model=Response)
def list_permission_menus(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    perms = RbacDao.get_permissions(db, limit=200)
    menu_map = {}
    for p in perms:
        if p.menu not in menu_map:
            menu_map[p.menu] = []
        menu_map[p.menu].append({
            "id": p.id,
            "name": p.name,
            "code": p.code,
            "description": p.description,
        })
    return Response(code=200, message="success", data=menu_map)
