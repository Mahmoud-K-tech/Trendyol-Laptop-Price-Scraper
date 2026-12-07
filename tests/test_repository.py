"""
Integration tests for database repository operations.

Tests CRUD operations and database interactions.
"""

import pytest
from bson import ObjectId

from src.database.repositories import LaptopRepository
from src.database.documents import LaptopDocument
from src.models.base import Laptop
from src.exceptions import DuplicateItemException, DatabaseException


@pytest.mark.asyncio
class TestLaptopRepository:
    """Tests for laptop repository."""

    @pytest.fixture
    async def repository(self, test_db) -> LaptopRepository:
        """Provide repository instance with test database."""
        return LaptopRepository()

    async def test_create_laptop_success(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test successfully creating a laptop."""
        result = await repository.create(sample_laptop_dto)

        assert result.product_name == sample_laptop_dto.product_name
        assert result.price == sample_laptop_dto.price
        assert result.id is not None

    async def test_create_laptop_duplicate_url(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test that duplicate URLs are prevented."""
        await repository.create(sample_laptop_dto)

        # Attempt to create duplicate
        with pytest.raises(DuplicateItemException):
            await repository.create(sample_laptop_dto)

    async def test_find_all_laptops(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test retrieving all laptops."""
        await repository.create(sample_laptop_dto)

        laptops = await repository.find_all()

        assert len(laptops) >= 1
        assert any(l.product_name == sample_laptop_dto.product_name for l in laptops)

    async def test_find_one_by_brand(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test finding laptop by brand."""
        await repository.create(sample_laptop_dto)

        found = await repository.find_one(brand=sample_laptop_dto.brand)

        assert found is not None
        assert found.brand == sample_laptop_dto.brand

    async def test_find_one_not_found(self, repository: LaptopRepository):
        """Test finding non-existent laptop."""
        found = await repository.find_one(brand="NonExistent")

        assert found is None

    async def test_exists_true(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test checking existence of existing laptop."""
        await repository.create(sample_laptop_dto)

        exists = await repository.exists(brand=sample_laptop_dto.brand)

        assert exists is True

    async def test_exists_false(self, repository: LaptopRepository):
        """Test checking existence of non-existent laptop."""
        exists = await repository.exists(brand="NonExistent")

        assert exists is False

    async def test_update_laptop(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test updating laptop information."""
        created = await repository.create(sample_laptop_dto)
        updated = await repository.update(created.id, {"rating": 4.8})

        assert updated is not None
        assert updated.rating == 4.8
        assert updated.product_name == sample_laptop_dto.product_name

    async def test_delete_laptop(
        self, repository: LaptopRepository, sample_laptop_dto: Laptop
    ):
        """Test deleting a laptop."""
        created = await repository.create(sample_laptop_dto)
        deleted = await repository.delete(created.id)

        assert deleted is True

        found = await repository.find_by_id(created.id)
        assert found is None
