"""
MongoDB document models using Beanie ODM.

Defines the database schema with validation and indexing.
"""

from typing import Optional

from beanie import Document, Indexed
from pydantic import Field


class LaptopDocument(Document):
    """
    MongoDB document for laptop products.

    Includes indexing for efficient queries and unique constraints.
    """

    product_name: str
    price: float
    rating: Optional[float] = None
    review_count: int = 0
    brand: str
    url: Indexed(str, unique=True)  # Unique index to prevent duplicates

    class Settings:
        """Beanie document settings."""

        name = "laptops"
        indexes = [
            "product_name",
            "brand",
            "price",
        ]
