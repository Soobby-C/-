from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import verify_password, create_access_token, decode_access_token
from dao.user_dao import UserDao
from schemas.user import LoginRequest, TokenResponse, UserInfo, Response
from models.user import User

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/login", response_model=Response)
def admin_login(request: LoginRequest, db: Session = Depends(get_db)):
    """管理员登录（非管理员返回角色信息，由前端跳转）"""
    user = UserDao.get_user_by_username(db, request.username)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账号或密码错误"
        )

    if not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账号或密码错误"
        )

    access_token = create_access_token(data={"sub": user.id, "role": user.role})

    return Response(
        code=200,
        message="登录成功",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserInfo(
                id=user.id,
                name=user.name,
                username=user.username,
                role=user.role,
                created_at=user.created_at
            )
        }
    )


@router.get("/check", response_model=Response)
def check_admin(request: Request, db: Session = Depends(get_db)):
    """验证当前token是否有效且用户是管理员"""
    authorization = request.headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未提供认证凭据")

    token = authorization[7:]
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Token无效或已过期")

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Token无效")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")

    if user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足，需要管理员权限")

    return Response(
        code=200,
        message="验证通过",
        data={
            "user": UserInfo(
                id=user.id,
                name=user.name,
                username=user.username,
                role=user.role,
                created_at=user.created_at
            )
        }
    )
