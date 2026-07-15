"""内容审核模型"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Index
from sqlalchemy.sql import func
from core.database import Base


class ModerationLog(Base):
    """审核记录"""
    __tablename__ = "moderation_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    audit_type = Column(String(20), nullable=False, comment="审核类型: chat/crawl")
    target_id = Column(Integer, nullable=False, comment="目标ID（消息ID或采集数据ID）")
    target_content = Column(Text, nullable=True, comment="被审核的内容摘要")
    target_user = Column(String(100), nullable=True, comment="相关用户名（聊天审核）")
    target_source = Column(String(100), nullable=True, comment="数据来源（采集审核）")
    ai_model_id = Column(Integer, nullable=True, comment="使用的AI模型ID")
    ai_model_name = Column(String(100), nullable=True, comment="AI模型名称")
    ai_result = Column(String(20), nullable=True, comment="AI审核结果")
    ai_reason = Column(Text, nullable=True, comment="AI审核理由")
    ai_raw_response = Column(Text, nullable=True, comment="AI原始返回")
    status = Column(String(20), default="pending", comment="处理状态: pending/actioned")
    action = Column(String(50), nullable=True, comment="人工操作")
    action_by = Column(String(100), nullable=True, comment="操作人")
    action_at = Column(DateTime, nullable=True, comment="操作时间")
    created_at = Column(DateTime, server_default=func.now(), comment="审核时间")

    __table_args__ = (
        Index("idx_audit_type", "audit_type"),
        Index("idx_status", "status"),
        Index("idx_target", "audit_type", "target_id"),
        Index("idx_created", "created_at"),
    )
