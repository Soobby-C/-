from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float
from sqlalchemy.sql import func
from core.database import Base


class AiModel(Base):
    __tablename__ = "ai_models"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="模型显示名称")
    model_id = Column(String(100), nullable=False, comment="模型ID（如 gpt-4o、deepseek-chat）")
    provider = Column(String(50), nullable=False, default="openai", comment="提供商（openai/azure/custom）")
    base_url = Column(String(500), nullable=False, comment="API基础地址")
    api_key = Column(String(500), nullable=False, comment="API密钥")
    is_default = Column(Boolean, default=False, comment="是否为默认模型")
    is_active = Column(Boolean, default=True, comment="是否启用")
    temperature = Column(Float, default=0.7, comment="默认温度参数")
    max_tokens = Column(Integer, default=4096, comment="最大token数")
    description = Column(String(500), nullable=True, comment="模型描述")
    extra_config = Column(Text, nullable=True, comment="额外配置（JSON格式）")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
