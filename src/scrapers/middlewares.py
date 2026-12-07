

import asyncio
from typing import Any, Optional

from scrapy import Spider
from scrapy.http import Request, Response
from scrapy.exceptions import IgnoreRequest

from src.config import Config
from src.exceptions import NetworkException


class RetryMiddleware:


    RETRY_TIMES_ATTR = "retry_times"
    RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

    def process_response(
        self, request: Request, response: Response, spider: Spider
    ) -> Response | Request:

        if response.status in self.RETRY_HTTP_CODES:
            return self._retry_request(request, spider)

        return response

    def process_exception(
        self, request: Request, exception: Exception, spider: Spider
    ) -> Optional[Request]:

        if isinstance(exception, (OSError, NetworkException)):
            return self._retry_request(request, spider)

        spider.logger.error(f"Request failed: {str(exception)}")
        return None

    def _retry_request(self, request: Request, spider: Spider) -> Optional[Request]:

        retry_times = request.meta.get(self.RETRY_TIMES_ATTR, 0)

        if retry_times < Config.SCRAPY_RETRY_COUNT:
            retry_request = request.copy()
            retry_request.meta[self.RETRY_TIMES_ATTR] = retry_times + 1

            # Exponential backoff
            delay = 2 ** retry_times
            spider.logger.warning(
                f"Retrying {request.url} (attempt {retry_times + 1}, "
                f"delay {delay}s)"
            )

            retry_request.callback = request.callback
            return retry_request

        spider.logger.error(
            f"Max retries exceeded for {request.url} after "
            f"{Config.SCRAPY_RETRY_COUNT} attempts"
        )
        return None


class RateLimitMiddleware:


    def __init__(self, delay: float = 1.0):

        self.delay = delay
        self.last_request_time: Optional[float] = None

    @classmethod
    def from_crawler(cls, crawler: Any) -> "RateLimitMiddleware":
        delay = crawler.settings.getfloat("DOWNLOAD_DELAY", 1.0)
        return cls(delay=delay)

    def process_request(self, request: Request, spider: Spider) -> None:

        import time

        if self.last_request_time:
            elapsed = time.time() - self.last_request_time
            if elapsed < self.delay:
                sleep_time = self.delay - elapsed
                spider.logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
                asyncio.sleep(sleep_time)

        self.last_request_time = time.time()
