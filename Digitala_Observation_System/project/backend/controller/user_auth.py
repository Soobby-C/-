from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import verify_password, get_password_hash, create_access_token, get_current_user
from dao.user_dao import UserDao
from models.user import User
from schemas.user import LoginRequest, RegisterRequest, TokenResponse, UserInfo, Response

router = APIRouter(prefix="/api/user", tags=["user"])


@router.post("/login", response_model=Response)
def user_login(request: LoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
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


@router.get("/profile", response_model=Response)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取当前用户个人信息"""
    return Response(code=200, message="success", data={
        "id": current_user.id,
        "name": current_user.name,
        "username": current_user.username,
        "role": current_user.role,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        "updated_at": current_user.updated_at.isoformat() if current_user.updated_at else None,
    })


@router.put("/profile", response_model=Response)
def update_profile(
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新个人信息（仅允许修改姓名）"""
    new_name = (payload.get("name") or "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="姓名不能为空")
    if len(new_name) > 100:
        raise HTTPException(status_code=400, detail="姓名长度不能超过100")

    current_user.name = new_name
    db.commit()
    db.refresh(current_user)
    return Response(code=200, message="更新成功", data={
        "id": current_user.id,
        "name": current_user.name,
        "username": current_user.username,
        "role": current_user.role,
    })


@router.put("/password", response_model=Response)
def change_password(
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改密码"""
    old_password = payload.get("old_password") or ""
    new_password = payload.get("new_password") or ""

    if not old_password or not new_password:
        raise HTTPException(status_code=400, detail="原密码和新密码不能为空")
    if len(new_password) < 6:
        raise HTTPException(status_code=400, detail="新密码长度不能少于6位")
    if len(new_password) > 50:
        raise HTTPException(status_code=400, detail="新密码长度不能超过50位")
    if old_password == new_password:
        raise HTTPException(status_code=400, detail="新密码不能与原密码相同")

    if not verify_password(old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="原密码错误")

    current_user.hashed_password = get_password_hash(new_password)
    db.commit()
    return Response(code=200, message="密码修改成功")


@router.post("/register", response_model=Response)
def user_register(request: RegisterRequest, db: Session = Depends(get_db)):
    """用户注册"""
    # 检查用户名是否已存在
    existing_user = UserDao.get_user_by_username(db, request.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该账号已被注册"
        )
    
    # 创建用户
    user = UserDao.create_user(
        db=db,
        name=request.name,
        username=request.username,
        password=request.password,
        role="user"
    )
    
    # 自动登录
    access_token = create_access_token(data={"sub": user.id, "role": user.role})
    
    return Response(
        code=200,
        message="注册成功",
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
