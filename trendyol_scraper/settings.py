import os

from src.config import Config

BOT_NAME = "trendyol_scraper"

SPIDER_MODULES = ["src.scrapers"]
NEWSPIDER_MODULE = "src.scrapers"

ROBOTSTXT_OBEY = False

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/91.0.4472.124 Safari/537.36"
)

OBEY_ROBOTSTXT = True
CONCURRENT_REQUESTS = 16
DOWNLOAD_DELAY = 1
RANDOMIZE_DOWNLOAD_DELAY = True

COOKIES_ENABLED = True

DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware': 110,
    'scrapy.downloadermiddlewares.downloadtimeout.DownloadTimeoutMiddleware': 350,
    
   # 'src.scrapers.middlewares.RateLimitMiddleware': 543,
   # 'src.scrapers.middlewares.RetryMiddleware': 550,
}

ITEM_PIPELINES = {
    "src.scrapers.pipelines.LaptopValidationPipeline": 300,
    "src.scrapers.pipelines.LaptopDatabasePipeline": 400,
}


DOWNLOAD_TIMEOUT = Config.SCRAPY_TIMEOUT
RETRY_TIMES = Config.SCRAPY_RETRY_COUNT
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

LOG_LEVEL = "DEBUG"
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"

TELNETCONSOLE_ENABLED = False

EXTENSIONS = {
    "scrapy.extensions.telnet.TelnetConsole": None,
}



TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"