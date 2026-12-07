"""
Configuration management for the scraper application.

Uses environment variables for sensitive data and application settings.
"""

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration class."""

    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "trendyol_scraper")
    SCRAPY_TIMEOUT: int = int(os.getenv("SCRAPY_TIMEOUT", "10"))
    SCRAPY_RETRY_COUNT: int = int(os.getenv("SCRAPY_RETRY_COUNT", "3"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls) -> None:
        """Validate critical configuration values."""
        if not cls.MONGODB_URL:
            raise ValueError("MONGODB_URL environment variable is required")
        if not cls.MONGODB_DB_NAME:
            raise ValueError("MONGODB_DB_NAME environment variable is required")
