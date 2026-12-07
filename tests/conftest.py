"""
Pytest configuration and shared fixtures.

Provides test database setup and mock data for testing.
"""

import asyncio
from typing import AsyncGenerator

import pytest
from beanie import init_beanie
from mongomock_motor import AsyncMongoMockClient as AsyncClient

from src.database.documents import LaptopDocument
from src.models.base import Laptop


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_db() -> AsyncGenerator[AsyncClient, None]:
    """
    Create a test MongoDB connection.

    Uses mongomock-motor for in-memory testing without external dependencies
    (no real MongoDB server required to run the test suite or CI).
    """
    client = AsyncClient()
    db = client["test_trendyol_scraper"]

    await init_beanie(database=db, document_models=[LaptopDocument])

    yield db

    # Cleanup
    await client.drop_database("test_trendyol_scraper")
    client.close()


@pytest.fixture
def sample_laptop_dto() -> Laptop:
    """Provide a sample laptop DTO for testing."""
    return Laptop(
        product_name="Dell XPS 13",
        price=999.99,
        rating=4.5,
        review_count=42,
        brand="Dell",
        url="https://trendyol.com/dell-xps-13",
    )


@pytest.fixture
def sample_laptop_data() -> dict:
    """Provide sample laptop data as dictionary."""
    return {
        "product_name": "HP Pavilion 15",
        "price": 1299.99,
        "rating": 4.2,
        "review_count": 28,
        "brand": "HP",
        "url": "https://trendyol.com/hp-pavilion-15",
    }
