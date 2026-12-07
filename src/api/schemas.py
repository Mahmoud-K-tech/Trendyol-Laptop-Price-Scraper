"""
Response schemas for API endpoints.

Uses Pydantic models for request/response validation.
"""

from typing import List, Optional

from pydantic import BaseModel, Field


class LaptopResponse(BaseModel):
    """Laptop response schema."""

    id: Optional[str] = None
    product_name: str
    price: float
    rating: Optional[float] = None
    review_count: int
    brand: str
    url: str

    class Config:
        """Pydantic configuration."""

        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "product_name": "Dell XPS 13",
                "price": 999.99,
                "rating": 4.5,
                "review_count": 42,
                "brand": "Dell",
                "url": "https://trendyol.com/...",
            }
        }


class LaptopFilterRequest(BaseModel):
    """Request schema for filtering laptops."""

    brand: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_rating: Optional[float] = None
    skip: int = Field(0, ge=0)
    limit: int = Field(10, ge=1, le=100)

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "brand": "Dell",
                "min_price": 500,
                "max_price": 2000,
                "min_rating": 4.0,
                "skip": 0,
                "limit": 10,
            }
        }


class PaginatedResponse(BaseModel):
    """Generic paginated response."""

    total: int
    skip: int
    limit: int
    items: List[LaptopResponse]


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    database: str
    message: str
