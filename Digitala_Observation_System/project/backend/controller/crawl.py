from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, text as sql_text
from core.database import get_db
from core.security import get_current_admin_user
from models.user import User
from models.crawl import CrawlSource, CrawledData
from dao.crawl_dao import CrawlSourceDao, CrawledDataDao
from schemas.user import Response
from service.crawl_service import crawl_sync, PRESET_SOURCES
from service.deep_crawl_service import deep_crawl_and_analyze_sync
import json

router = APIRouter(prefix="/api/admin", tags=["数据采集管理"])


# ========== Schemas ==========

class SourceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    url_template: str
    selector_type: str = "css"  # css / xpath
    item_selector: Optional[str] = None
    title_selector: Optional[str] = None
    link_selector: Optional[str] = None
    content_selector: Optional[str] = None
    date_selector: Optional[str] = None
    crawl_depth: int = 1
    custom_params: Optional[str] = None
    custom_headers: Optional[str] = None
    enabled: bool = True
    source_type: str = "custom"


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    url_template: Optional[str] = None
    selector_type: Optional[str] = None
    item_selector: Optional[str] = None
    title_selector: Optional[str] = None
    link_selector: Optional[str] = None
    content_selector: Optional[str] = None
    date_selector: Optional[str] = None
    crawl_depth: Optional[int] = None
    custom_params: Optional[str] = None
    custom_headers: Optional[str] = None
    enabled: Optional[bool] = None
    source_type: Optional[str] = None


class CrawlRequest(BaseModel):
    source_id: int
    keyword: str
    max_pages: int = 1


class BatchStatusUpdate(BaseModel):
    data_ids: List[int]
    status: str  # saved / discarded


# ========== 数据源管理 API ==========

@router.get("/crawl/sources", response_model=Response)
def list_sources(
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取数据源列表"""
    sources = CrawlSourceDao.get_all(db, keyword)
    items = [source_to_dict(s) for s in sources]
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.get("/crawl/sources/{source_id}", response_model=Response)
def get_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取数据源详情"""
    source = CrawlSourceDao.get_by_id(db, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    return Response(code=200, message="success", data=source_to_dict(source))


@router.post("/crawl/sources", response_model=Response)
def create_source(
    req: SourceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """创建数据源"""
    source = CrawlSourceDao.create(db, **req.dict())
    return Response(code=200, message="创建成功", data=source_to_dict(source))


@router.put("/crawl/sources/{source_id}", response_model=Response)
def update_source(
    source_id: int,
    req: SourceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """更新数据源"""
    source = CrawlSourceDao.update(db, source_id, **req.dict(exclude_none=True))
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    return Response(code=200, message="更新成功", data=source_to_dict(source))


@router.delete("/crawl/sources/{source_id}", response_model=Response)
def delete_source(
    source_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """删除数据源"""
    if not CrawlSourceDao.delete(db, source_id):
        raise HTTPException(status_code=404, detail="数据源不存在")
    return Response(code=200, message="删除成功", data=None)


@router.get("/crawl/sources/presets/list", response_model=Response)
def list_presets(
    current_user: User = Depends(get_current_admin_user),
):
    """获取预设数据源模板（新浪新闻、百度新闻等）"""
    return Response(code=200, message="success", data={"items": PRESET_SOURCES})


@router.post("/crawl/sources/preset/{preset_key}", response_model=Response)
def create_from_preset(
    preset_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """从预设模板创建数据源（如已存在则更新选择器配置）"""
    if preset_key not in PRESET_SOURCES:
        raise HTTPException(status_code=400, detail="未知的预设模板")
    preset = PRESET_SOURCES[preset_key]
    # 检查是否已存在同类型的数据源，存在则更新选择器
    existing = db.query(CrawlSource).filter(CrawlSource.source_type == preset.get("source_type")).first()
    if existing:
        existing.url_template = preset["url_template"]
        existing.item_selector = preset["item_selector"]
        existing.title_selector = preset["title_selector"]
        existing.link_selector = preset["link_selector"]
        existing.content_selector = preset["content_selector"]
        existing.date_selector = preset["date_selector"]
        existing.selector_type = preset["selector_type"]
        existing.crawl_depth = preset.get("crawl_depth", 1)
        db.commit()
        db.refresh(existing)
        return Response(code=200, message="已更新数据源配置", data=source_to_dict(existing))
    source = CrawlSourceDao.create(db, **preset)
    return Response(code=200, message="创建成功", data=source_to_dict(source))


# ========== 数据采集 API ==========

@router.post("/crawl/run", response_model=Response)
def run_crawl(
    req: CrawlRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """执行数据采集，返回爬取结果（未保存）"""
    source = CrawlSourceDao.get_by_id(db, req.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    if not source.enabled:
        raise HTTPException(status_code=400, detail="数据源已禁用")

    # 执行爬取
    try:
        results = crawl_sync(source, req.keyword, req.max_pages)
    except Exception as e:
        # 爬取异常时返回友好错误响应（不抛500），让前端能正常显示错误提示
        return Response(code=500, message=f"爬取失败: {str(e)[:200]}", data={"items": [], "total": 0, "error": str(e)[:200]})

    # 检查是否有错误
    if results and len(results) == 1 and "error" in results[0]:
        error_msg = results[0]["error"]
        # 对常见错误提供更友好的提示
        if "navigating" in error_msg.lower():
            error_msg = "页面正在加载中，请稍后重试"
        elif "timeout" in error_msg.lower():
            error_msg = "页面加载超时，请检查数据源URL或稍后重试"
        elif "antibot" in error_msg.lower() or "anti-bot" in error_msg.lower():
            error_msg = "目标网站有反爬机制，建议更换数据源或稍后重试"
        return Response(code=500, message=error_msg, data={"items": [], "total": 0, "error": error_msg})

    # 保存爬取结果到数据库（状态为 pending）
    saved_items = []
    for item in results:
        if item.get("title") or item.get("content"):
            data = CrawledDataDao.create(
                db,
                source_id=source.id,
                source_name=source.name,
                keyword=req.keyword,
                title=item.get("title", ""),
                url=item.get("url", ""),
                content=item.get("content", ""),
                summary=item.get("summary", ""),
                publish_date=item.get("publish_date", ""),
                status="pending",
                raw_data=json.dumps(item, ensure_ascii=False),
            )
            saved_items.append(crawled_data_to_dict(data))

    # 更新数据源统计
    CrawlSourceDao.increment_crawled(db, source.id, len(saved_items))

    return Response(code=200, message=f"采集完成，共获取 {len(saved_items)} 条数据", data={"items": saved_items, "total": len(saved_items)})


# ========== 采集数据管理 API ==========

@router.get("/crawl/data", response_model=Response)
def list_crawled_data(
    status: Optional[str] = None,
    source_id: Optional[int] = None,
    keyword: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取爬取的数据列表"""
    items = CrawledDataDao.get_all(db, status, source_id, keyword, limit, offset)
    total = CrawledDataDao.count(db, status)
    return Response(code=200, message="success", data={"items": [crawled_data_to_dict(d) for d in items], "total": total})


@router.post("/crawl/data/batch-status", response_model=Response)
def batch_update_status(
    req: BatchStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """批量更新数据状态（保存/丢弃）"""
    if req.status not in ("saved", "discarded"):
        raise HTTPException(status_code=400, detail="状态值无效，仅支持 saved/discarded")
    count = CrawledDataDao.batch_update_status(db, req.data_ids, req.status)
    return Response(code=200, message=f"已更新 {count} 条数据状态", data={"count": count})


@router.put("/crawl/data/{data_id}/status", response_model=Response)
def update_data_status(
    data_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """更新单条数据状态"""
    if status not in ("saved", "discarded", "pending"):
        raise HTTPException(status_code=400, detail="状态值无效")
    data = CrawledDataDao.update_status(db, data_id, status)
    if not data:
        raise HTTPException(status_code=404, detail="数据不存在")
    return Response(code=200, message="更新成功", data=crawled_data_to_dict(data))


@router.delete("/crawl/data/{data_id}", response_model=Response)
def delete_crawled_data(
    data_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """删除爬取的数据"""
    if not CrawledDataDao.delete(db, data_id):
        raise HTTPException(status_code=404, detail="数据不存在")
    return Response(code=200, message="删除成功", data=None)


@router.get("/crawl/data/stats", response_model=Response)
def crawl_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取采集统计信息"""
    total = CrawledDataDao.count(db)
    saved = CrawledDataDao.count(db, "saved")
    pending = CrawledDataDao.count(db, "pending")
    discarded = CrawledDataDao.count(db, "discarded")
    sources_count = len(CrawlSourceDao.get_all(db))
    return Response(code=200, message="success", data={
        "total": total,
        "saved": saved,
        "pending": pending,
        "discarded": discarded,
        "sources_count": sources_count,
    })


# ========== 采集任务记录 API ==========

@router.get("/crawl/tasks", response_model=Response)
def list_crawl_tasks(
    keyword: Optional[str] = None,
    source_id: Optional[int] = None,
    status: Optional[str] = None,  # all / success / partial / failed
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """
    获取采集任务记录列表：按 关键字 + 数据源 + 采集时间(分钟) 分组聚合
    每次执行采集视为一个任务，返回任务级统计信息
    """
    # 基础查询：按 keyword + source_id + 采集日期(精确到分钟) 分组
    base_filter = []
    if keyword:
        base_filter.append(CrawledData.keyword.contains(keyword))
    if source_id:
        base_filter.append(CrawledData.source_id == source_id)

    # 使用 DATE_FORMAT 将 created_at 截断到分钟，作为任务标识
    time_bucket = func.date_format(CrawledData.created_at, '%Y-%m-%d %H:%i').label('time_bucket')

    query = db.query(
        time_bucket,
        CrawledData.keyword,
        CrawledData.source_id,
        CrawledData.source_name,
        func.count(CrawledData.id).label('total_count'),
        func.sum(func.IF(CrawledData.status == 'saved', 1, 0)).label('saved_count'),
        func.sum(func.IF(CrawledData.status == 'pending', 1, 0)).label('pending_count'),
        func.sum(func.IF(CrawledData.status == 'discarded', 1, 0)).label('discarded_count'),
        func.sum(func.IF(CrawledData.deep_status == 'completed', 1, 0)).label('deep_completed_count'),
        func.sum(func.IF(CrawledData.deep_status == 'failed', 1, 0)).label('deep_failed_count'),
        func.min(CrawledData.created_at).label('started_at'),
        func.max(CrawledData.created_at).label('finished_at'),
    ).filter(*base_filter)

    # 状态过滤
    if status == 'success':
        query = query.having(func.sum(func.IF(CrawledData.status == 'saved', 1, 0)) > 0)
    elif status == 'pending':
        query = query.having(func.sum(func.IF(CrawledData.status == 'pending', 1, 0)) > 0)
    elif status == 'discarded':
        query = query.having(func.sum(func.IF(CrawledData.status == 'discarded', 1, 0)) > 0)

    query = query.group_by(
        time_bucket, CrawledData.keyword, CrawledData.source_id, CrawledData.source_name
    ).order_by(desc(sql_text('started_at')))

    # 总数（用于分页）
    total = query.count()

    # 分页
    items_raw = query.offset(offset).limit(limit).all()

    tasks = []
    for row in items_raw:
        total_count = int(row.total_count or 0)
        saved_count = int(row.saved_count or 0)
        pending_count = int(row.pending_count or 0)
        discarded_count = int(row.discarded_count or 0)
        deep_completed = int(row.deep_completed_count or 0)
        deep_failed = int(row.deep_failed_count or 0)

        # 推导任务状态
        if saved_count == total_count and total_count > 0:
            task_status = 'success'
        elif discarded_count == total_count and total_count > 0:
            task_status = 'discarded'
        elif pending_count == total_count:
            task_status = 'pending'
        else:
            task_status = 'partial'

        # 生成任务ID
        task_id = f"TASK-{row.source_id or 0}-{row.time_bucket.replace('-', '').replace(' ', '').replace(':', '')}"

        tasks.append({
            "id": task_id,
            "keyword": row.keyword or '',
            "source_id": row.source_id,
            "source_name": row.source_name or '未知数据源',
            "total_count": total_count,
            "saved_count": saved_count,
            "pending_count": pending_count,
            "discarded_count": discarded_count,
            "deep_completed_count": deep_completed,
            "deep_failed_count": deep_failed,
            "status": task_status,
            "started_at": row.started_at.isoformat() if row.started_at else None,
            "finished_at": row.finished_at.isoformat() if row.finished_at else None,
        })

    # 统计概览
    all_tasks_query = db.query(
        func.count(func.distinct(
            func.concat(CrawledData.keyword, '_', CrawledData.source_id, '_', func.date_format(CrawledData.created_at, '%Y-%m-%d %H:%i'))
        )).label('total_tasks')
    ).filter(*base_filter)
    total_tasks = all_tasks_query.scalar() or 0

    return Response(code=200, message="success", data={
        "items": tasks,
        "total": total,
        "total_tasks": total_tasks,
    })


@router.get("/crawl/tasks/{task_id}/data", response_model=Response)
def get_task_data(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取某个采集任务下的所有数据详情"""
    # task_id 格式: TASK-{source_id}-{YYYYMMDDHHmm}
    # 解析 task_id
    try:
        parts = task_id.split('-')
        source_id = int(parts[1])
        time_str = parts[2]
        # 转换为 YYYY-MM-DD HH:MM
        time_bucket = f"{time_str[:4]}-{time_str[4:6]}-{time_str[6:8]} {time_str[8:10]}:{time_str[10:12]}"
    except (IndexError, ValueError):
        raise HTTPException(status_code=400, detail="任务ID格式无效")

    # 查询该任务的所有数据
    items = db.query(CrawledData).filter(
        CrawledData.source_id == source_id,
        func.date_format(CrawledData.created_at, '%Y-%m-%d %H:%i') == time_bucket,
    ).order_by(desc(CrawledData.created_at)).all()

    return Response(code=200, message="success", data={
        "items": [crawled_data_to_dict(d) for d in items],
        "total": len(items),
        "task_id": task_id,
        "time_bucket": time_bucket,
    })


# ========== 智能深度采集 API ==========

@router.get("/crawl/dashboard/stats", response_model=Response)
def dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """
    数智大屏统计接口：聚合深度采集后的数据
    返回: 总量、各状态数、地点分布(经纬度)、热词、主题分布、数据源分布等
    """
    from collections import Counter
    import re

    # 1. 基础统计
    total = db.query(CrawledData).count()
    saved = db.query(CrawledData).filter(CrawledData.status == "saved").count()
    pending = db.query(CrawledData).filter(CrawledData.status == "pending").count()
    deep_completed = db.query(CrawledData).filter(CrawledData.deep_status == "completed").count()
    sources_count = db.query(CrawlSource).count()

    # 2. 拉取所有深度采集完成的数据
    deep_items = db.query(CrawledData).filter(CrawledData.deep_status == "completed").all()

    # 3. 聚合关键词热词（top 30）
    keyword_counter = Counter()
    location_counter = Counter()
    topic_counter = Counter()
    org_counter = Counter()

    for item in deep_items:
        if item.key_entities:
            try:
                entities = json.loads(item.key_entities)
                for k in entities.get("keywords", []):
                    if k and len(k) < 30:
                        keyword_counter[k] += 1
                for loc in entities.get("locations", []):
                    if loc and len(loc) < 50:
                        location_counter[loc] += 1
                for t in entities.get("topics", []):
                    if t:
                        topic_counter[t] += 1
                for o in entities.get("organizations", []):
                    if o and len(o) < 50:
                        org_counter[o] += 1
            except (json.JSONDecodeError, TypeError):
                pass

    # 4. 热词列表（按频次排序，附带大小级别）
    hot_words = []
    top_keywords = keyword_counter.most_common(30)
    if top_keywords:
        max_count = top_keywords[0][1] or 1
        for kw, count in top_keywords:
            # 根据频次计算大小级别 1-5
            ratio = count / max_count
            if ratio > 0.8:
                size = 5
            elif ratio > 0.6:
                size = 4
            elif ratio > 0.4:
                size = 3
            elif ratio > 0.2:
                size = 2
            else:
                size = 1
            hot_words.append({"name": kw, "value": count, "size": size})

    # 5. 地点分布（按频次排序）
    locations = []
    for loc, count in location_counter.most_common(50):
        locations.append({"name": loc, "value": count})

    # 6. 主题分布
    topics = []
    for topic, count in topic_counter.most_common(20):
        topics.append({"name": topic, "value": count})

    # 7. 机构分布
    organizations = []
    for org, count in org_counter.most_common(20):
        organizations.append({"name": org, "value": count})

    # 8. 数据源分布（按 source_name 聚合）
    sources_dist = []
    source_counter = Counter()
    all_items = db.query(CrawledData).all()
    for item in all_items:
        if item.source_name:
            source_counter[item.source_name] += 1
    total_items = sum(source_counter.values()) or 1
    colors = ['#0037b0', '#0891b2', '#4f46e5', '#747686', '#1d4ed8', '#004c6e']
    for i, (name, count) in enumerate(source_counter.most_common(10)):
        sources_dist.append({
            "name": name,
            "count": count,
            "percent": round(count / total_items * 100, 1),
            "color": colors[i % len(colors)],
        })

    # 9. 最近 7 天采集趋势
    from datetime import timedelta
    trend = []
    today = datetime.now().date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day + timedelta(days=1), datetime.min.time())
        day_count = db.query(CrawledData).filter(
            CrawledData.created_at >= day_start,
            CrawledData.created_at < day_end,
        ).count()
        trend.append({"date": day.strftime("%m-%d"), "count": day_count})

    return Response(code=200, message="success", data={
        "total": total,
        "saved": saved,
        "pending": pending,
        "deep_completed": deep_completed,
        "sources_count": sources_count,
        "hot_words": hot_words,
        "locations": locations,
        "topics": topics,
        "organizations": organizations,
        "sources_distribution": sources_dist,
        "trend": trend,
    })


@router.post("/crawl/data/{data_id}/deep-crawl", response_model=Response)
def deep_crawl_data(
    data_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """
    对指定数据执行智能深度采集：
    1. 使用 crawl4ai 爬取URL的完整markdown内容
    2. 调用默认AI模型清洗整理内容，提取关键信息和生成摘要
    3. 结果保存到数据库
    """
    data = db.query(CrawledData).filter(CrawledData.id == data_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="数据不存在")

    if not data.url:
        return Response(code=400, message="该数据没有URL，无法进行深度采集", data=None)

    # 标记为处理中
    data.deep_status = "processing"
    db.commit()

    try:
        # 执行深度采集 + AI分析
        result = deep_crawl_and_analyze_sync(data.url, db)

        if result["success"]:
            data.deep_content = result["markdown"]
            data.ai_summary = result["ai_summary"]
            data.key_entities = json.dumps(result["key_entities"], ensure_ascii=False)
            data.deep_status = "completed"
            data.deep_crawled_at = datetime.now()
            data.deep_error = None
            db.commit()
            db.refresh(data)
            return Response(
                code=200,
                message="智能深度采集完成",
                data=crawled_data_to_dict(data),
            )
        else:
            # 即使AI分析失败，也保存爬取到的markdown
            if result["markdown"]:
                data.deep_content = result["markdown"]
            data.deep_status = "failed"
            data.deep_error = result["error"]
            data.deep_crawled_at = datetime.now()
            db.commit()
            db.refresh(data)
            return Response(
                code=500,
                message=f"深度采集失败: {result['error']}",
                data=crawled_data_to_dict(data),
            )
    except Exception as e:
        data.deep_status = "failed"
        data.deep_error = str(e)[:500]
        data.deep_crawled_at = datetime.now()
        db.commit()
        return Response(
            code=500,
            message=f"深度采集异常: {str(e)[:200]}",
            data=None,
        )


@router.get("/crawl/data/{data_id}/deep-result", response_model=Response)
def get_deep_crawl_result(
    data_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """获取深度采集结果详情"""
    data = db.query(CrawledData).filter(CrawledData.id == data_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="数据不存在")

    key_entities = None
    if data.key_entities:
        try:
            key_entities = json.loads(data.key_entities)
        except (json.JSONDecodeError, TypeError):
            key_entities = None

    return Response(code=200, message="success", data={
        "id": data.id,
        "title": data.title,
        "url": data.url,
        "deep_content": data.deep_content,
        "ai_summary": data.ai_summary,
        "key_entities": key_entities,
        "deep_status": data.deep_status,
        "deep_crawled_at": data.deep_crawled_at.isoformat() if data.deep_crawled_at else None,
        "deep_error": data.deep_error,
    })


# ========== 辅助函数 ==========

def source_to_dict(s: CrawlSource) -> dict:
    return {
        "id": s.id,
        "name": s.name,
        "description": s.description,
        "url_template": s.url_template,
        "selector_type": s.selector_type,
        "item_selector": s.item_selector,
        "title_selector": s.title_selector,
        "link_selector": s.link_selector,
        "content_selector": s.content_selector,
        "date_selector": s.date_selector,
        "crawl_depth": s.crawl_depth,
        "custom_params": s.custom_params,
        "custom_headers": s.custom_headers,
        "enabled": s.enabled,
        "source_type": s.source_type,
        "total_crawled": s.total_crawled,
        "last_crawled_at": s.last_crawled_at.isoformat() if s.last_crawled_at else None,
        "created_at": s.created_at.isoformat() if s.created_at else None,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }


def crawled_data_to_dict(d: CrawledData) -> dict:
    # 解析key_entities JSON
    key_entities = None
    if d.key_entities:
        try:
            key_entities = json.loads(d.key_entities)
        except (json.JSONDecodeError, TypeError):
            key_entities = None

    return {
        "id": d.id,
        "source_id": d.source_id,
        "source_name": d.source_name,
        "keyword": d.keyword,
        "title": d.title,
        "url": d.url,
        "content": d.content,
        "summary": d.summary,
        "author": d.author,
        "publish_date": d.publish_date,
        "status": d.status,
        "raw_data": d.raw_data,
        "created_at": d.created_at.isoformat() if d.created_at else None,
        "saved_at": d.saved_at.isoformat() if d.saved_at else None,
        # 深度采集字段
        "deep_content": d.deep_content,
        "ai_summary": d.ai_summary,
        "key_entities": key_entities,
        "deep_status": d.deep_status,
        "deep_crawled_at": d.deep_crawled_at.isoformat() if d.deep_crawled_at else None,
        "deep_error": d.deep_error,
    }
