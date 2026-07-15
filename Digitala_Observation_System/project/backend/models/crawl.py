from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float, JSON
from sqlalchemy.sql import func
from core.database import Base


class CrawlSource(Base):
    """爬虫数据源配置"""
    __tablename__ = "crawl_sources"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="数据源名称")
    description = Column(String(500), nullable=True, comment="数据源描述")
    # URL模板，支持 {keyword} 占位符
    url_template = Column(String(1000), nullable=False, comment="URL模板，支持{keyword}占位符")
    # 爬取规则
    selector_type = Column(String(20), default="css", comment="选择器类型: css/xpath")
    item_selector = Column(String(500), nullable=True, comment="列表项选择器")
    title_selector = Column(String(500), nullable=True, comment="标题选择器")
    link_selector = Column(String(500), nullable=True, comment="链接选择器")
    content_selector = Column(String(500), nullable=True, comment="内容选择器")
    date_selector = Column(String(500), nullable=True, comment="日期选择器")
    # 爬取深度
    crawl_depth = Column(Integer, default=1, comment="爬取深度，1=只爬列表页，2=爬取详情页")
    # 自定义参数（JSON格式）
    custom_params = Column(Text, nullable=True, comment="自定义参数JSON")
    # 自定义请求头
    custom_headers = Column(Text, nullable=True, comment="自定义请求头JSON")
    # 状态
    enabled = Column(Boolean, default=True, comment="是否启用")
    # 预设类型: sina/baidu/custom
    source_type = Column(String(20), default="custom", comment="数据源类型: sina/baidu/custom")
    # 统计
    total_crawled = Column(Integer, default=0, comment="累计爬取数量")
    last_crawled_at = Column(DateTime, nullable=True, comment="最后爬取时间")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")


class CrawledData(Base):
    """爬取的数据"""
    __tablename__ = "crawled_data"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    source_id = Column(Integer, nullable=True, comment="数据源ID")
    source_name = Column(String(100), nullable=True, comment="数据源名称")
    keyword = Column(String(200), nullable=True, comment="采集关键字")
    title = Column(String(500), nullable=True, comment="标题")
    url = Column(String(1000), nullable=True, comment="原始链接")
    content = Column(Text, nullable=True, comment="内容")
    summary = Column(Text, nullable=True, comment="摘要")
    author = Column(String(100), nullable=True, comment="作者")
    publish_date = Column(String(50), nullable=True, comment="发布日期")
    # 状态: pending/saved/discarded
    status = Column(String(20), default="pending", comment="状态: pending/saved/discarded")
    # 元数据
    raw_data = Column(Text, nullable=True, comment="原始数据JSON")
    created_at = Column(DateTime, server_default=func.now(), comment="采集时间")
    saved_at = Column(DateTime, nullable=True, comment="保存时间")

    # 智能深度采集字段
    deep_content = Column(Text, nullable=True, comment="深度采集的Markdown原始内容")
    ai_summary = Column(Text, nullable=True, comment="AI生成的页面内容摘要")
    key_entities = Column(Text, nullable=True, comment="AI提取的关键信息JSON（关键词、地名、人名、机构等）")
    deep_status = Column(String(20), default="none", comment="深度采集状态: none/processing/completed/failed")
    deep_crawled_at = Column(DateTime, nullable=True, comment="深度采集完成时间")
    deep_error = Column(String(500), nullable=True, comment="深度采集错误信息")
