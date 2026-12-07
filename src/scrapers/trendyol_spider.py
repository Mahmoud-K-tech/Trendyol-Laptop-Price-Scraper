import scrapy
from src.scrapers.parsers import TrendyolLaptopParser

class TrendyolLaptopsSpider(scrapy.Spider):
    name = "trendyol_laptops"
    start_urls = ["https://www.trendyol.com/laptop-x-c103108"]
    
    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "LOG_LEVEL": "INFO",
        "DOWNLOAD_TIMEOUT": 60,
        "COOKIES_ENABLED": True,
        "DOWNLOAD_HANDLERS": {"https": "scrapy_impersonate.ImpersonateDownloadHandler"},
        "DEFAULT_REQUEST_HEADERS": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Connection": "keep-alive",
        }
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.parser = TrendyolLaptopParser()

    def start_requests(self):
        for url in self.start_urls:
            self.logger.info(f"🚀 STABLE START REQUEST TO: {url}")
            yield scrapy.Request(
                url=url,
                callback=self.parse,
                dont_filter=True, 
                meta={"impersonate": "chrome120", "dont_cache": True} 
            )

    def parse(self, response):
        self.logger.info(f"✅ PAGE RECEIVED! Status: {response.status}")
        
        try:
            products = self.parser.parse_list_page(response)
            self.logger.info(f"📦 Found {len(products)} products")

            if not products:
                self.logger.warning(f"⚠️ Page loaded but no products. Title: {response.css('title::text').get()}")

            for product in products:
                yield scrapy.Request(
                    url=product["url"],
                    callback=self.parse_product,
                    errback=self.errback_httpbin,
                    meta={"impersonate": "chrome120"} 
                )

            # Pagination
            current_page = response.meta.get('page', 1)
            if current_page < 3:
                next_page = current_page + 1
                next_url = f"https://www.trendyol.com/laptop-x-c103108?pi={next_page}"
                yield scrapy.Request(
                    url=next_url,
                    callback=self.parse,
                    meta={'page': next_page, "impersonate": "chrome120"}
                )

        except Exception as error:
            self.logger.error(f"❌ Error parsing list page: {str(error)}")

    def parse_product(self, response):
        try:
            item = self.parser.parse_product_page(response)
            self.logger.info(f"💾 Saving: {item['product_name'][:30]}... | {item['price']} TL")
            yield item
        except Exception as error:
            self.logger.error(f"Error parsing product: {str(error)}")

    def errback_httpbin(self, failure):
        self.logger.error(f"❌ Request failed: {failure.request.url} - {failure.value}")