from sqlalchemy.orm import Session
from models.ai_model import AiModel
from typing import Optional, List


class AiModelDao:
    @staticmethod
    def get_all(db: Session, active_only: bool = False) -> List[AiModel]:
        query = db.query(AiModel)
        if active_only:
            query = query.filter(AiModel.is_active == True)
        return query.order_by(AiModel.is_default.desc(), AiModel.id.desc()).all()

    @staticmethod
    def get_by_id(db: Session, model_id: int) -> Optional[AiModel]:
        return db.query(AiModel).filter(AiModel.id == model_id).first()

    @staticmethod
    def get_default(db: Session) -> Optional[AiModel]:
        return db.query(AiModel).filter(AiModel.is_default == True, AiModel.is_active == True).first()

    @staticmethod
    def create(db: Session, name: str, model_id: str, provider: str, base_url: str, api_key: str,
               temperature: float = 0.7, max_tokens: int = 4096, description: str = None,
               extra_config: str = None, is_default: bool = False) -> AiModel:
        if is_default:
            AiModelDao._clear_default(db)
        model = AiModel(
            name=name, model_id=model_id, provider=provider, base_url=base_url,
            api_key=api_key, temperature=temperature, max_tokens=max_tokens,
            description=description, extra_config=extra_config, is_default=is_default
        )
        db.add(model)
        db.commit()
        db.refresh(model)
        return model

    @staticmethod
    def update(db: Session, id: int, **kwargs) -> Optional[AiModel]:
        model = db.query(AiModel).filter(AiModel.id == id).first()
        if not model:
            return None
        if kwargs.get('is_default'):
            AiModelDao._clear_default(db)
        for key, value in kwargs.items():
            if value is not None and hasattr(model, key):
                setattr(model, key, value)
        db.commit()
        db.refresh(model)
        return model

    @staticmethod
    def delete(db: Session, model_id: int) -> bool:
        model = db.query(AiModel).filter(AiModel.id == model_id).first()
        if not model:
            return False
        db.delete(model)
        db.commit()
        return True

    @staticmethod
    def set_default(db: Session, model_id: int) -> Optional[AiModel]:
        model = db.query(AiModel).filter(AiModel.id == model_id).first()
        if not model:
            return None
        AiModelDao._clear_default(db)
        model.is_default = True
        db.commit()
        db.refresh(model)
        return model

    @staticmethod
    def _clear_default(db: Session):
        db.query(AiModel).filter(AiModel.is_default == True).update({AiModel.is_default: False})
