

from abc import ABC, abstractmethod
from typing import Any, Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class BaseDTO(BaseModel):
    """
    Base Data Transfer Object.

    Provides common fields and configurations for all DTOs.
    """

    class Config:
        """Pydantic configuration."""

        populate_by_name = True
        arbitrary_types_allowed = True


class Laptop(BaseDTO):
    """
    Laptop data model.

    Represents a laptop product scraped from Trendyol.
    """

    id: Optional[Any] = Field(default=None, alias="_id")
    
    product_name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    review_count: int = Field(default=0, ge=0)
    brand: str = Field(..., min_length=1)
    url: str = Field(..., min_length=1)

    class Config:
        """Pydantic configuration."""

        from_attributes = True
        json_schema_extra = {
            "example": {
                "product_name": "Dell XPS 13",
                "price": 999.99,
                "rating": 4.5,
                "review_count": 42,
                "brand": "Dell",
                "url": "https://trendyol.com/...",
            }
        }


class RepositoryInterface(ABC, Generic[T]):


    @abstractmethod
    async def create(self, item: T) -> T:
        """Create a new item in the repository."""

    @abstractmethod
    async def find_by_id(self, item_id: str) -> Optional[T]:
        """Find an item by its ID."""

    @abstractmethod
    async def find_all(self) -> List[T]:
        """Retrieve all items from the repository."""

    @abstractmethod
    async def find_one(self, **filters: Any) -> Optional[T]:
        """Find a single item matching the given filters."""

    @abstractmethod
    async def update(self, item_id: str, data: dict[str, Any]) -> Optional[T]:
        """Update an existing item."""

    @abstractmethod
    async def delete(self, item_id: str) -> bool:
        """Delete an item by its ID."""

    @abstractmethod
    async def exists(self, **filters: Any) -> bool:
        """Check if an item exists matching the given filters."""