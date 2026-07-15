import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.database import SessionLocal
from models.user import User
from core.security import get_password_hash

def add_test_data():
    db = SessionLocal()
    try:
        test_users = [
            {
                "name": "李华",
                "username": "lihua",
                "password": "test123456",
                "role": "user"
            },
            {
                "name": "王芳",
                "username": "wangfang",
                "password": "test123456",
                "role": "user"
            },
            {
                "name": "赵强",
                "username": "zhaoqiang",
                "password": "test123456",
                "role": "user"
            },
            {
                "name": "陈敏",
                "username": "chenmin",
                "password": "test123456",
                "role": "user"
            },
            {
                "name": "超级管理员",
                "username": "superadmin",
                "password": "admin123",
                "role": "admin"
            },
        ]

        for u in test_users:
            existing = db.query(User).filter(User.username == u["username"]).first()
            if not existing:
                user = User(
                    name=u["name"],
                    username=u["username"],
                    hashed_password=get_password_hash(u["password"]),
                    role=u["role"]
                )
                db.add(user)
                print(f"  添加用户: {u['username']} / {u['password']} ({u['role']})")
            else:
                print(f"  用户 {u['username']} 已存在，跳过")

        db.commit()
        print("\n测试数据添加完成！")
    finally:
        db.close()

if __name__ == "__main__":
    add_test_data()
