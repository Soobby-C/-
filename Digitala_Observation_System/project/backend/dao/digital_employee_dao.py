from sqlalchemy.orm import Session
from models.digital_employee import Skill, DigitalEmployee
from typing import Optional, List


class SkillDao:
    @staticmethod
    def get_all(db: Session, enabled_only: bool = False) -> List[Skill]:
        query = db.query(Skill)
        if enabled_only:
            query = query.filter(Skill.enabled == True)
        return query.order_by(Skill.id.desc()).all()

    @staticmethod
    def get_by_id(db: Session, skill_id: int) -> Optional[Skill]:
        return db.query(Skill).filter(Skill.id == skill_id).first()

    @staticmethod
    def get_by_name(db: Session, name: str) -> Optional[Skill]:
        return db.query(Skill).filter(Skill.name == name).first()

    @staticmethod
    def create(db: Session, **kwargs) -> Skill:
        skill = Skill(**kwargs)
        db.add(skill)
        db.commit()
        db.refresh(skill)
        return skill

    @staticmethod
    def update(db: Session, id: int, **kwargs) -> Optional[Skill]:
        skill = db.query(Skill).filter(Skill.id == id).first()
        if not skill:
            return None
        for key, value in kwargs.items():
            if value is not None and hasattr(skill, key):
                setattr(skill, key, value)
        db.commit()
        db.refresh(skill)
        return skill

    @staticmethod
    def delete(db: Session, skill_id: int) -> bool:
        skill = db.query(Skill).filter(Skill.id == skill_id).first()
        if not skill:
            return False
        db.delete(skill)
        db.commit()
        return True


class DigitalEmployeeDao:
    @staticmethod
    def get_all(db: Session) -> List[DigitalEmployee]:
        return db.query(DigitalEmployee).order_by(DigitalEmployee.id.desc()).all()

    @staticmethod
    def get_by_id(db: Session, employee_id: int) -> Optional[DigitalEmployee]:
        return db.query(DigitalEmployee).filter(DigitalEmployee.id == employee_id).first()

    @staticmethod
    def create(db: Session, **kwargs) -> DigitalEmployee:
        employee = DigitalEmployee(**kwargs)
        db.add(employee)
        db.commit()
        db.refresh(employee)
        return employee

    @staticmethod
    def update(db: Session, id: int, **kwargs) -> Optional[DigitalEmployee]:
        employee = db.query(DigitalEmployee).filter(DigitalEmployee.id == id).first()
        if not employee:
            return None
        for key, value in kwargs.items():
            if value is not None and hasattr(employee, key):
                setattr(employee, key, value)
        db.commit()
        db.refresh(employee)
        return employee

    @staticmethod
    def delete(db: Session, employee_id: int) -> bool:
        employee = db.query(DigitalEmployee).filter(DigitalEmployee.id == employee_id).first()
        if not employee:
            return False
        db.delete(employee)
        db.commit()
        return True
