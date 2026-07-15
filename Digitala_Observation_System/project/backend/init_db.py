import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.database import SessionLocal, engine, Base
from models.user import User
from core.security import get_password_hash

def init_db():
    """初始化数据库，创建表并插入默认管理员账号"""
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 创建默认管理员账号
        admin = User(
            name="系统管理员",
            username="admin",
            hashed_password=get_password_hash("admin123"),
            role="admin"
        )
        db.add(admin)
        db.commit()
        print("默认管理员账号创建成功: admin / admin123")
    except Exception as e:
        db.rollback()
        print(f"管理员账号已存在或创建失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
