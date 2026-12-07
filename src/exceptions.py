"""
Custom exceptions for the scraper application.

Provides clear error handling with domain-specific exceptions.
"""


class ScraperException(Exception):
    """Base exception for scraper errors."""

    pass


class DatabaseException(ScraperException):
    """Raised when database operations fail."""

    pass


class ValidationException(ScraperException):
    """Raised when data validation fails."""

    pass


class NetworkException(ScraperException):
    """Raised when network requests fail."""

    pass


class DuplicateItemException(DatabaseException):
    """Raised when attempting to insert a duplicate item."""

    pass
