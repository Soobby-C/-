from sqlalchemy.orm import Session
from models.rbac import RbacRole, RbacPermission, role_permissions, user_roles
from models.user import User
from typing import List, Optional


class RbacDao:
    # ===== 角色 =====
    @staticmethod
    def get_roles(db: Session, skip: int = 0, limit: int = 100) -> List[RbacRole]:
        return db.query(RbacRole).offset(skip).limit(limit).all()

    @staticmethod
    def get_role_by_id(db: Session, role_id: int) -> Optional[RbacRole]:
        return db.query(RbacRole).filter(RbacRole.id == role_id).first()

    @staticmethod
    def get_role_by_code(db: Session, code: str) -> Optional[RbacRole]:
        return db.query(RbacRole).filter(RbacRole.code == code).first()

    @staticmethod
    def create_role(db: Session, name: str, code: str, description: str = None,
                    level: int = 1, is_system: bool = False) -> RbacRole:
        role = RbacRole(name=name, code=code, description=description,
                        level=level, is_system=is_system)
        db.add(role)
        db.commit()
        db.refresh(role)
        return role

    @staticmethod
    def update_role(db: Session, role: RbacRole, **kwargs) -> RbacRole:
        for key, value in kwargs.items():
            if value is not None and hasattr(role, key) and key != 'id':
                setattr(role, key, value)
        db.commit()
        db.refresh(role)
        return role

    @staticmethod
    def delete_role(db: Session, role_id: int) -> bool:
        role = db.query(RbacRole).filter(RbacRole.id == role_id).first()
        if not role:
            return False
        if role.is_system:
            return False
        db.delete(role)
        db.commit()
        return True

    @staticmethod
    def set_role_permissions(db: Session, role_id: int, permission_ids: List[int]) -> RbacRole:
        role = db.query(RbacRole).filter(RbacRole.id == role_id).first()
        if not role:
            return None
        permissions = db.query(RbacPermission).filter(RbacPermission.id.in_(permission_ids)).all()
        role.permissions = permissions
        db.commit()
        db.refresh(role)
        return role

    @staticmethod
    def get_role_user_count(db: Session, role_id: int) -> int:
        return db.query(user_roles).filter(user_roles.c.role_id == role_id).count()

    # ===== 权限 =====
    @staticmethod
    def get_permissions(db: Session, skip: int = 0, limit: int = 100) -> List[RbacPermission]:
        return db.query(RbacPermission).offset(skip).limit(limit).all()

    @staticmethod
    def get_permission_by_id(db: Session, perm_id: int) -> Optional[RbacPermission]:
        return db.query(RbacPermission).filter(RbacPermission.id == perm_id).first()

    @staticmethod
    def get_permissions_by_menu(db: Session, menu: str) -> List[RbacPermission]:
        return db.query(RbacPermission).filter(RbacPermission.menu == menu).all()

    @staticmethod
    def create_permission(db: Session, name: str, code: str, menu: str,
                          description: str = None) -> RbacPermission:
        perm = RbacPermission(name=name, code=code, menu=menu, description=description)
        db.add(perm)
        db.commit()
        db.refresh(perm)
        return perm

    @staticmethod
    def update_permission(db: Session, perm: RbacPermission, **kwargs) -> RbacPermission:
        for key, value in kwargs.items():
            if value is not None and hasattr(perm, key) and key != 'id':
                setattr(perm, key, value)
        db.commit()
        db.refresh(perm)
        return perm

    @staticmethod
    def delete_permission(db: Session, perm_id: int) -> bool:
        perm = db.query(RbacPermission).filter(RbacPermission.id == perm_id).first()
        if not perm:
            return False
        db.delete(perm)
        db.commit()
        return True

    # ===== 用户角色 =====
    @staticmethod
    def set_user_roles(db: Session, user_id: int, role_ids: List[int]) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        roles = db.query(RbacRole).filter(RbacRole.id.in_(role_ids)).all()
        user.rbac_roles = roles
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_user_permissions(db: Session, user_id: int) -> List[RbacPermission]:
        """获取用户通过角色关联的所有权限"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return []
        perms = set()
        for role in user.rbac_roles:
            for perm in role.permissions:
                perms.add(perm)
        return list(perms)


class AdminUserDao:
    @staticmethod
    def get_users_paginated(db: Session, page: int = 1, page_size: int = 10,
                            search: str = None, role: str = None) -> dict:
        query = db.query(User)
        if search:
            query = query.filter(
                (User.name.contains(search)) | (User.username.contains(search))
            )
        if role:
            query = query.filter(User.role == role)
        total = query.count()
        users = query.offset((page - 1) * page_size).limit(page_size).all()
        return {
            "items": users,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }

    @staticmethod
    def create_user(db: Session, name: str, username: str, password: str,
                    role: str = "user", role_ids: List[int] = None) -> User:
        from core.security import get_password_hash
        user = User(
            name=name,
            username=username,
            hashed_password=get_password_hash(password),
            role=role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        if role_ids:
            roles = db.query(RbacRole).filter(RbacRole.id.in_(role_ids)).all()
            user.rbac_roles = roles
            db.commit()
            db.refresh(user)
        return user

    @staticmethod
    def update_user(db: Session, user: User, **kwargs) -> User:
        role_ids = kwargs.pop('role_ids', None)
        password = kwargs.pop('password', None)

        for key, value in kwargs.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)

        if password:
            from core.security import get_password_hash
            user.hashed_password = get_password_hash(password)

        if role_ids is not None:
            roles = db.query(RbacRole).filter(RbacRole.id.in_(role_ids)).all()
            user.rbac_roles = roles

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        db.delete(user)
        db.commit()
        return True
