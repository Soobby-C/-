"""测试 crawl4ai 使用 Edge 浏览器"""
import asyncio
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, BrowserConfig


async def test_crawl():
    url = "https://search.sina.com.cn/?q=人工智能&c=news&sort=time"

    # 使用 Microsoft Edge 浏览器
    browser_config = BrowserConfig(
        browser_type="chromium",
        channel="msedge",
        headless=True,
        verbose=True,
    )

    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "crawl4ai")
    os.makedirs(base_dir, exist_ok=True)
    print(f"Base directory: {base_dir}")

    run_config = CrawlerRunConfig(
        word_count_threshold=10,
        exclude_external_links=True,
        remove_overlay_elements=True,
    )

    try:
        async with AsyncWebCrawler(config=browser_config, base_directory=base_dir) as crawler:
            print("Crawler initialized successfully")
            result = await crawler.arun(url=url, config=run_config)
            print(f"Success: {result.success}")
            if result.success:
                print(f"Markdown length: {len(result.markdown) if result.markdown else 0}")
                if result.markdown:
                    print(f"First 500 chars of markdown: {result.markdown[:500]}")
            else:
                print(f"Error: {result.error_message}")
    except Exception as e:
        print(f"Exception: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_crawl())
