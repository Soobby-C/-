from sqlalchemy.orm import Session
from models.user import User
from core.security import get_password_hash


class UserDao:
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def create_user(db: Session, name: str, username: str,
                    password: str, role: str = "user") -> User:
        user = User(
            name=name,
            username=username,
            hashed_password=get_password_hash(password),
            role=role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
