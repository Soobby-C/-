"""
智能深度采集服务
1. 使用 crawl4ai 爬取目标 URL 的完整 markdown 内容
2. 调用默认 AI 模型对内容进行清洗整理，提取关键信息和生成摘要
3. 将结果保存到数据库
"""
import asyncio
import json
import os
from datetime import datetime
from typing import Optional, Dict, Any, Tuple

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, BrowserConfig

# 设置 crawl4ai 基础目录
_BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "crawl4ai")
os.makedirs(_BASE_DIR, exist_ok=True)
os.environ.setdefault("CRAWL4_AI_BASE_DIRECTORY", _BASE_DIR)


async def deep_crawl_url(url: str) -> Dict[str, Any]:
    """
    深度爬取指定URL，返回完整的markdown内容
    返回: {"success": bool, "markdown": str, "error": str, "title": str}
    """
    browser_config = BrowserConfig(
        browser_type="chromium",
        chrome_channel="msedge",
        headless=True,
        verbose=False,
    )

    run_config = CrawlerRunConfig(
        word_count_threshold=10,
        exclude_external_links=True,
        remove_overlay_elements=True,
        process_iframes=False,
        wait_until="networkidle",
        page_timeout=60000,
        delay_before_return_html=2.0,
    )

    max_retries = 2
    last_error = None

    async with AsyncWebCrawler(config=browser_config, base_directory=_BASE_DIR) as crawler:
        result = None
        for attempt in range(max_retries + 1):
            try:
                result = await crawler.arun(url=url, config=run_config)
                if result.success:
                    break
                last_error = result.error_message or "爬取失败"
                if "navigating" in last_error.lower() and attempt < max_retries:
                    await asyncio.sleep(2)
                    continue
                break
            except Exception as e:
                last_error = str(e)
                if "navigating" in last_error.lower() and attempt < max_retries:
                    await asyncio.sleep(2)
                    continue
                break

        if result is None or not result.success:
            return {"success": False, "markdown": "", "error": last_error or "爬取失败", "title": ""}

        # 截取前8000字符，避免超出模型上下文
        markdown = result.markdown or ""
        if len(markdown) > 8000:
            markdown = markdown[:8000]

        # 从metadata中提取标题
        title = ""
        if hasattr(result, "metadata") and result.metadata:
            title = result.metadata.get("title", "") if isinstance(result.metadata, dict) else ""

        return {
            "success": True,
            "markdown": markdown,
            "error": "",
            "title": title,
        }


def build_ai_system_prompt() -> str:
    """构建AI系统提示词"""
    return """你是一个专业的内容分析助手。请对用户提供的网页Markdown内容进行清洗和整理。

要求：
1. 生成一段简洁的内容摘要（200-400字），概括文章的核心内容
2. 提取文章中的关键信息，分类整理为：
   - keywords: 核心关键词（3-8个）
   - locations: 涉及的地名（如无则为空数组）
   - persons: 涉及的人名（如无则为空数组）
   - organizations: 涉及的机构/公司/组织（如无则为空数组）
   - events: 涉及的事件（如无则为空数组）
   - dates: 涉及的日期或时间（如无则为空数组）
   - topics: 主题分类（如科技、教育、财经、政治等1-3个）

请严格按照以下JSON格式输出，不要添加任何其他文字说明：
{
  "summary": "内容摘要文本",
  "keywords": ["关键词1", "关键词2"],
  "locations": ["地名1"],
  "persons": ["人名1"],
  "organizations": ["机构1"],
  "events": ["事件1"],
  "dates": ["日期1"],
  "topics": ["主题1"]
}"""


def build_ai_user_prompt(markdown: str) -> str:
    """构建AI用户提示词"""
    return f"""请分析以下网页内容：

{markdown}

请按照系统提示的要求输出JSON格式的分析结果。"""


async def analyze_with_ai(
    markdown: str,
    db=None,
) -> Tuple[str, Dict[str, Any]]:
    """
    调用AI模型分析内容
    返回: (ai_summary, key_entities_dict)
    """
    # 延迟导入，避免循环依赖
    from controller.ai_model import _call_ai_model
    from dao.ai_model_dao import AiModelDao
    from sqlalchemy.orm import Session

    system_prompt = build_ai_system_prompt()
    user_prompt = build_ai_user_prompt(markdown)

    # 调用默认模型
    ai_result = await _call_ai_model(db, None, system_prompt, user_prompt)

    # 解析JSON结果
    ai_summary = ""
    key_entities = {
        "keywords": [],
        "locations": [],
        "persons": [],
        "organizations": [],
        "events": [],
        "dates": [],
        "topics": [],
    }

    # 尝试提取JSON（AI返回可能包含markdown代码块）
    json_str = ai_result.strip()
    if "```json" in json_str:
        start = json_str.find("```json") + 7
        end = json_str.find("```", start)
        if end > start:
            json_str = json_str[start:end].strip()
    elif "```" in json_str:
        start = json_str.find("```") + 3
        end = json_str.find("```", start)
        if end > start:
            json_str = json_str[start:end].strip()

    # 尝试找到JSON的起始和结束
    brace_start = json_str.find("{")
    brace_end = json_str.rfind("}")
    if brace_start >= 0 and brace_end > brace_start:
        json_str = json_str[brace_start:brace_end + 1]

    try:
        parsed = json.loads(json_str)
        ai_summary = parsed.get("summary", "").strip()
        for key in key_entities.keys():
            if key in parsed and isinstance(parsed[key], list):
                key_entities[key] = parsed[key]
    except (json.JSONDecodeError, TypeError) as e:
        # JSON解析失败，把原始AI输出作为摘要
        ai_summary = ai_result.strip()[:500]
        key_entities["_parse_error"] = str(e)

    return ai_summary, key_entities


async def deep_crawl_and_analyze(url: str, db=None) -> Dict[str, Any]:
    """
    完整的深度采集流程：
    1. 爬取URL获取markdown内容
    2. 调用AI模型分析内容
    返回: {
        "success": bool,
        "markdown": str,
        "ai_summary": str,
        "key_entities": dict,
        "error": str
    }
    """
    # 步骤1：深度爬取
    crawl_result = await deep_crawl_url(url)
    if not crawl_result["success"]:
        return {
            "success": False,
            "markdown": "",
            "ai_summary": "",
            "key_entities": {},
            "error": crawl_result["error"],
        }

    markdown = crawl_result["markdown"]
    if not markdown or len(markdown) < 50:
        return {
            "success": False,
            "markdown": markdown,
            "ai_summary": "",
            "key_entities": {},
            "error": "页面内容过少，无法进行分析",
        }

    # 步骤2：AI分析
    try:
        ai_summary, key_entities = await analyze_with_ai(markdown, db)
        return {
            "success": True,
            "markdown": markdown,
            "ai_summary": ai_summary,
            "key_entities": key_entities,
            "error": "",
        }
    except Exception as e:
        return {
            "success": False,
            "markdown": markdown,
            "ai_summary": "",
            "key_entities": {},
            "error": f"AI分析失败: {str(e)[:200]}",
        }


def deep_crawl_and_analyze_sync(url: str, db=None) -> Dict[str, Any]:
    """同步包装异步深度采集函数"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(deep_crawl_and_analyze(url, db))
    finally:
        loop.close()
