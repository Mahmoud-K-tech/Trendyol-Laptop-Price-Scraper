import sys
import os
from scrapy.cmdline import execute

if sys.platform == "win32":
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

def main():
    if os.path.exists(".env"):
        print("Loading environment variables...")
    
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))

    cmd = [
        "scrapy", 
        "crawl", 
        "trendyol_laptops",
        "-s", "ROBOTSTXT_OBEY=False",
        "-s", "DOWNLOAD_TIMEOUT=30",
        "-s", "LOG_LEVEL=INFO" 
    ]
    
    print("🚀 Starting Scraper with Classic Method...")
    execute(cmd)

if __name__ == "__main__":
    main()