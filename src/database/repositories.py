"""
Repository implementation for laptop data persistence.

Follows the Repository pattern with type-safe database operations.
"""

from typing import Any, List, Optional

from src.database.documents import LaptopDocument
from src.exceptions import DuplicateItemException, DatabaseException
from src.models.base import Laptop, RepositoryInterface


class LaptopRepository(RepositoryInterface[Laptop]):
    """
    Repository for laptop data operations.

    Implements CRUD operations with Beanie ODM.
    """

    async def create(self, item: Laptop) -> Laptop:
        """
        Create a new laptop entry.

        Prevents duplicate URLs.
        """
        try:
            # Check for duplicates
            if await self.exists(url=item.url):
                raise DuplicateItemException(f"Laptop with URL {item.url} already exists")

            # Create document
            doc = LaptopDocument(**item.model_dump(exclude={"id"}))
            saved_doc = await doc.insert()

            # Convert back to DTO
            result_dict = saved_doc.model_dump(by_alias=True)
            result_dict["id"] = str(saved_doc.id)
            return Laptop(**result_dict)
        except DuplicateItemException:
            raise
        except Exception as error:
            raise DatabaseException(f"Failed to create laptop: {str(error)}") from error

    async def find_by_id(self, item_id: str) -> Optional[Laptop]:
        """Find laptop by MongoDB ObjectId."""
        try:
            from bson import ObjectId

            doc = await LaptopDocument.get(ObjectId(item_id))
            if doc is None:
                return None

            result_dict = doc.model_dump(by_alias=True)
            result_dict["id"] = str(doc.id)
            return Laptop(**result_dict)
        except Exception as error:
            raise DatabaseException(f"Failed to find laptop by ID: {str(error)}") from error

    async def find_all(self) -> List[Laptop]:
        """Retrieve all laptops."""
        try:
            docs = await LaptopDocument.find_all().to_list()
            return [
                Laptop(**{**doc.model_dump(by_alias=True), "id": str(doc.id)})
                for doc in docs
            ]
        except Exception as error:
            raise DatabaseException(f"Failed to retrieve all laptops: {str(error)}") from error

    async def find_one(self, **filters: Any) -> Optional[Laptop]:
        """Find a single laptop matching filters."""
        try:
            doc = await LaptopDocument.find_one(filters)
            if doc is None:
                return None

            result_dict = doc.model_dump(by_alias=True)
            result_dict["id"] = str(doc.id)
            return Laptop(**result_dict)
        except Exception as error:
            raise DatabaseException(f"Failed to find laptop: {str(error)}") from error

    async def update(self, item_id: str, data: dict[str, Any]) -> Optional[Laptop]:
        """Update a laptop entry."""
        try:
            from bson import ObjectId

            doc = await LaptopDocument.get(ObjectId(item_id))
            if doc is None:
                return None

            await doc.set(data)
            result_dict = doc.model_dump(by_alias=True)
            result_dict["id"] = str(doc.id)
            return Laptop(**result_dict)
        except Exception as error:
            raise DatabaseException(f"Failed to update laptop: {str(error)}") from error

    async def delete(self, item_id: str) -> bool:
        """Delete a laptop entry."""
        try:
            from bson import ObjectId

            doc = await LaptopDocument.get(ObjectId(item_id))
            if doc is None:
                return False

            result = await doc.delete()
            return result is not None
        except Exception as error:
            raise DatabaseException(f"Failed to delete laptop: {str(error)}") from error

    async def exists(self, **filters: Any) -> bool:
        """Check if a laptop exists matching filters."""
        try:
            doc = await LaptopDocument.find_one(filters)
            return doc is not None
        except Exception as error:
            raise DatabaseException(f"Failed to check existence: {str(error)}") from error
