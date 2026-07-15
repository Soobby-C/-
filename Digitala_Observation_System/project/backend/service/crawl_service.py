"""
爬虫服务 - 基于 crawl4ai 实现新闻数据采集
支持新浪新闻、百度新闻等数据源，支持自定义CSS/XPath选择器
"""
import asyncio
import json
import os
import re
from typing import Optional, List, Dict, Any
from urllib.parse import quote_plus, urljoin

# 设置 crawl4ai 的基础目录到项目可写目录，避免 RobotsParser 在不可写目录创建数据库
_BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "crawl4ai")
os.makedirs(_BASE_DIR, exist_ok=True)
os.environ.setdefault("CRAWL4_AI_BASE_DIRECTORY", _BASE_DIR)

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, BrowserConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy, JsonXPathExtractionStrategy

from models.crawl import CrawlSource
from dao.crawl_dao import CrawlSourceDao, CrawledDataDao


def build_url(url_template: str, keyword: str) -> str:
    """构建URL，替换 {keyword} 占位符"""
    encoded_keyword = quote_plus(keyword)
    return url_template.replace("{keyword}", encoded_keyword).replace("{kw}", encoded_keyword)


def build_extraction_strategy(source: CrawlSource):
    """根据数据源配置构建提取策略"""
    if not source.item_selector:
        return None

    schema = {
        "name": "News items",
        "baseSelector": source.item_selector,
        "fields": [],
    }

    if source.title_selector:
        schema["fields"].append({"name": "title", "selector": source.title_selector, "type": "text"})
    if source.link_selector:
        schema["fields"].append({"name": "url", "selector": source.link_selector, "type": "attribute", "attribute": "href"})
    if source.content_selector:
        schema["fields"].append({"name": "content", "selector": source.content_selector, "type": "text"})
    if source.date_selector:
        schema["fields"].append({"name": "publish_date", "selector": source.date_selector, "type": "text"})

    if not schema["fields"]:
        return None

    if source.selector_type == "xpath":
        return JsonXPathExtractionStrategy(schema)
    else:
        return JsonCssExtractionStrategy(schema)


async def crawl_with_source(source: CrawlSource, keyword: str, max_pages: int = 1) -> List[Dict[str, Any]]:
    """
    使用 crawl4ai 爬取数据
    返回爬取的数据列表
    """
    url = build_url(source.url_template, keyword)

    # 解析自定义参数
    custom_params = {}
    if source.custom_params:
        try:
            custom_params = json.loads(source.custom_params)
        except (json.JSONDecodeError, TypeError):
            pass

    # 解析自定义请求头
    custom_headers = {}
    if source.custom_headers:
        try:
            custom_headers = json.loads(source.custom_headers)
        except (json.JSONDecodeError, TypeError):
            pass

    # 构建提取策略
    extraction_strategy = build_extraction_strategy(source)

    # 构建爬取配置
    run_config_kwargs = {
        "word_count_threshold": 10,
        "exclude_external_links": True,
        "remove_overlay_elements": True,
        "process_iframes": False,
        "wait_until": "networkidle",  # 等待网络空闲，避免页面正在导航时获取内容
        "page_timeout": 60000,  # 页面超时60秒
        "delay_before_return_html": 2.0,  # 获取HTML前等待2秒，确保页面渲染完成
    }
    if extraction_strategy:
        run_config_kwargs["extraction_strategy"] = extraction_strategy
    if custom_headers:
        run_config_kwargs["headers"] = custom_headers

    run_config = CrawlerRunConfig(**run_config_kwargs)

    # 使用 Microsoft Edge 浏览器（通过 chrome_channel 参数指定，crawl4ai 内部使用此字段）
    browser_config = BrowserConfig(
        browser_type="chromium",
        chrome_channel="msedge",
        headless=True,
        verbose=False,
    )

    # 指定缓存目录，避免数据库文件权限问题
    base_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "crawl4ai")
    os.makedirs(base_dir, exist_ok=True)

    results = []

    # 支持重试机制，避免页面导航中导致的偶发失败
    max_retries = 2
    last_error = None
    async with AsyncWebCrawler(config=browser_config, base_directory=base_dir) as crawler:
        result = None
        for attempt in range(max_retries + 1):
            try:
                result = await crawler.arun(url=url, config=run_config)
                if result.success:
                    break
                last_error = result.error_message or "爬取失败"
                # 如果是页面导航错误，等待后重试
                if "navigating" in (last_error or "").lower() and attempt < max_retries:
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
            # 爬取失败，返回错误信息
            return [{"error": last_error or "爬取失败", "url": url}]

        # 如果配置了提取策略，使用提取的结构化数据
        if extraction_strategy and result.extracted_content:
            try:
                extracted = json.loads(result.extracted_content)
                if isinstance(extracted, list):
                    for item in extracted:
                        title = clean_text(item.get("title", "").strip()) if item.get("title") else ""
                        content = clean_text(item.get("content", "").strip()) if item.get("content") else ""
                        url = item.get("url", "").strip()
                        # 跳过无效标题或图片资源URL
                        if not title or not is_valid_news_title(title):
                            continue
                        if url.endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg', '.css', '.js')):
                            continue
                        results.append({
                            "title": title,
                            "url": url,
                            "content": content,
                            "publish_date": item.get("publish_date", "").strip() if item.get("publish_date") else "",
                            "summary": content[:200] if content else "",
                        })
            except (json.JSONDecodeError, TypeError):
                pass

        # 如果没有提取到结构化数据，尝试从markdown内容中解析
        if not results and result.markdown:
            results = parse_markdown_content(result.markdown, url, keyword)

        # 如果提取到了标题但 content/summary 为空，从markdown中补充摘要
        if results and result.markdown:
            markdown_text = result.markdown
            for item in results:
                if not item.get("content") and not item.get("summary"):
                    summary = extract_summary_from_markdown(markdown_text, item.get("title", ""), item.get("url", ""))
                    if summary:
                        item["content"] = summary
                        item["summary"] = summary[:200]

        # 如果深度爬取为2，爬取详情页
        if source.crawl_depth and source.crawl_depth >= 2 and results:
            detail_results = []
            for item in results[:10]:  # 限制最多爬取10个详情页
                if item.get("url"):
                    detail_url = item["url"]
                    if not detail_url.startswith("http"):
                        detail_url = urljoin(url, detail_url)

                    detail_config = CrawlerRunConfig(
                        word_count_threshold=10,
                        remove_overlay_elements=True,
                    )
                    detail_result = await crawler.arun(url=detail_url, config=detail_config)
                    if detail_result.success and detail_result.markdown:
                        # 提取正文内容（取前2000字符）
                        content = detail_result.markdown[:2000]
                        item["content"] = content
                        item["summary"] = content[:200]
                    detail_results.append(item)
            results = detail_results if detail_results else results

    return results


def clean_text(text: str) -> str:
    """清理文本中的markdown链接格式，提取纯文本"""
    if not text:
        return ""
    # 将 [text](url) 替换为 text
    text = re.sub(r'\[([^\]]*)\]\([^)]+\)', r'\1', text)
    # 移除图片标记 ![alt](url)
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', text)
    # 移除纯URL
    text = re.sub(r'https?://[^\s\)]+', '', text)
    # 移除多余的标点和空白
    text = re.sub(r'[\s]+', ' ', text).strip()
    # 移除开头的数字编号（如 "1", "2" 等热搜编号）
    text = re.sub(r'^\d+\s*', '', text)
    return text.strip()


def is_valid_news_title(title: str) -> bool:
    """判断标题是否为有效的新闻标题"""
    if not title or len(title) < 5:
        return False
    # 过滤包含太多特殊字符的标题
    special_chars = sum(1 for c in title if not c.isalnum() and c not in '，。！？、：；""''（）【】《》—…·')
    if special_chars > len(title) * 0.4:
        return False
    # 过滤导航类文本
    skip_patterns = ['登录', '注册', '首页', '更多', '下一页', '上一页', '关于我们', '联系方式',
                     'Copyright', 'copyright', '版权', '备案', '帮助', '反馈', '设置',
                     '百度首页', '新闻首页', '网页', '贴吧', '知道', '音乐', '图片', '视频', '地图',
                     '热搜榜', '民生榜', '财经榜', '热榜']
    if any(p in title for p in skip_patterns):
        return False
    return True


def extract_summary_from_markdown(markdown: str, title: str, url: str) -> str:
    """从markdown中根据标题或URL提取该条目的摘要文本"""
    if not markdown:
        return ""
    lines = markdown.split("\n")
    
    # 查找标题或URL所在行
    target_idx = -1
    for i, line in enumerate(lines):
        if title and title in line:
            target_idx = i
            break
        if url and url in line:
            target_idx = i
            break
    
    if target_idx == -1:
        return ""
    
    # 提取该行之后的内容作为摘要（最多5行）
    summary_lines = []
    for j in range(target_idx + 1, min(target_idx + 6, len(lines))):
        next_line = lines[j].strip()
        if not next_line:
            if summary_lines:
                break
            continue
        # 遇到下一个链接停止
        if re.match(r'\[([^\]]+)\]\(([^)]+)\)', next_line):
            break
        # 跳过纯URL行
        if next_line.startswith('http'):
            continue
        # 跳过markdown图片
        if next_line.startswith('!['):
            continue
        summary_lines.append(next_line)
    
    summary = ' '.join(summary_lines).strip()
    # 清理markdown链接格式，提取纯文本
    summary = clean_text(summary)
    return summary[:500] if summary else ""


def parse_markdown_content(markdown: str, source_url: str, keyword: str) -> List[Dict[str, Any]]:
    """从markdown内容中解析新闻条目（兜底方案）"""
    results = []
    lines = markdown.split("\n")

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        # 匹配markdown链接 [title](url)
        link_match = re.match(r'\[([^\]]+)\]\(([^)]+)\)', line)
        if link_match:
            title = clean_text(link_match.group(1).strip())
            url = link_match.group(2).strip()

            # 验证标题有效性
            if not is_valid_news_title(title):
                i += 1
                continue

            # 提取接下来的几行作为摘要
            summary_lines = []
            for j in range(i + 1, min(i + 6, len(lines))):
                next_line = lines[j].strip()
                if not next_line:
                    if summary_lines:
                        break
                    continue
                # 遇到下一个链接停止
                if re.match(r'\[([^\]]+)\]\(([^)]+)\)', next_line):
                    break
                # 跳过纯URL行
                if next_line.startswith('http'):
                    continue
                # 跳过markdown图片
                if next_line.startswith('!['):
                    continue
                summary_lines.append(next_line)

            summary = ' '.join(summary_lines).strip()
            summary = clean_text(summary)

            # 过滤掉摘要中包含太多URL的条目（说明不是有效新闻内容）
            if summary and summary.count('http') > 2:
                summary = ""

            results.append({
                "title": title,
                "url": url if url.startswith("http") else urljoin(source_url, url),
                "content": summary,
                "summary": summary[:200] if summary else "",
                "publish_date": "",
            })

        i += 1

    return results[:20]  # 限制最多20条


def crawl_sync(source: CrawlSource, keyword: str, max_pages: int = 1) -> List[Dict[str, Any]]:
    """同步包装异步爬取函数"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(crawl_with_source(source, keyword, max_pages))
    finally:
        loop.close()


# 预设数据源模板
PRESET_SOURCES = {
    "sina": {
        "name": "新浪新闻",
        "description": "新浪新闻搜索，支持关键字搜索新闻",
        "url_template": "https://search.sina.com.cn/?q={keyword}&c=news&sort=time",
        "selector_type": "css",
        "item_selector": "div.box-result",
        "title_selector": "h2 a",
        "link_selector": "h2 a",
        "content_selector": "p.content",
        "date_selector": "span.fgray_time",
        "crawl_depth": 1,
        "source_type": "sina",
    },
    "baidu": {
        "name": "百度新闻",
        "description": "百度新闻搜索，支持关键字搜索新闻",
        "url_template": "https://www.baidu.com/s?wd={keyword}&tn=news&rtt=1&medium=0",
        "selector_type": "css",
        "item_selector": "div.result-op[tpl='news-normal']",
        "title_selector": "h3 a",
        "link_selector": "h3 a",
        "content_selector": "span.c-color-text",
        "date_selector": "span.c-color-gray2",
        "crawl_depth": 1,
        "source_type": "baidu",
    },
}
