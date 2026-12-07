"""
FastAPI dependency injection setup.

Provides database and repository instances to route handlers.
"""

from typing import AsyncGenerator

from src.database.connection import DatabaseManager
from src.database.repositories import LaptopRepository


async def get_laptop_repository() -> AsyncGenerator[LaptopRepository, None]:
    """
    Dependency injection for laptop repository.

    Provides repository instance for API endpoints.
    """
    try:
        repository = LaptopRepository()
        yield repository
    finally:
        pass  # Repository cleanup if needed
