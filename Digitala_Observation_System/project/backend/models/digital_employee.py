from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float
from sqlalchemy.sql import func
from core.database import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="技能名称")
    type = Column(String(50), nullable=False, default="function_call", comment="技能类型: function_call/mcp/skill")
    description = Column(String(500), nullable=True, comment="技能描述")
    enabled = Column(Boolean, default=True, comment="是否启用")
    # Function Call 参数
    language = Column(String(20), default="python", comment="编程语言")
    code = Column(Text, nullable=True, comment="函数代码")
    parameters = Column(Text, nullable=True, comment="输入参数JSON Schema")
    dependencies = Column(Text, nullable=True, comment="环境依赖")
    # MCP 参数
    mcp_server_url = Column(String(500), nullable=True, comment="MCP服务地址")
    mcp_tool_name = Column(String(100), nullable=True, comment="MCP工具名称")
    mcp_transport = Column(String(20), default="sse", comment="传输方式: stdio/sse/streamable_http")
    mcp_auth = Column(Text, nullable=True, comment="认证信息JSON")
    # Skill 参数
    skill_md = Column(Text, nullable=True, comment="Skill Markdown内容")
    # 统计
    invocations = Column(Integer, default=0, comment="调用次数")
    latency = Column(String(20), default="-", comment="平均延迟")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")


class DigitalEmployee(Base):
    __tablename__ = "digital_employees"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="员工名称")
    model_id = Column(Integer, nullable=True, comment="关联的AI模型ID")
    model_name = Column(String(100), nullable=True, comment="模型名称（冗余存储）")
    model_provider = Column(String(50), nullable=True, comment="模型提供商")
    icon = Column(String(50), default="smart_toy", comment="图标")
    system_prompt = Column(Text, nullable=True, comment="系统提示词")
    skills = Column(Text, nullable=True, comment="技能名称列表，逗号分隔")
    active = Column(Boolean, default=False, comment="是否在线")
    calls = Column(Integer, default=0, comment="调用次数")
    success_rate = Column(String(20), default="-", comment="成功率")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
