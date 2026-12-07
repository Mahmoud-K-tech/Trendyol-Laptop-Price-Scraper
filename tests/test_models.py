"""
Unit tests for data models and validation.

Tests Pydantic model validation and field constraints.
"""

import pytest

from src.models.base import Laptop
from src.exceptions import ValidationException


class TestLaptopModel:
    """Tests for the Laptop DTO model."""

    def test_valid_laptop_creation(self, sample_laptop_dto: Laptop):
        """Test creating a valid laptop model."""
        assert sample_laptop_dto.product_name == "Dell XPS 13"
        assert sample_laptop_dto.price == 999.99
        assert sample_laptop_dto.rating == 4.5
        assert sample_laptop_dto.brand == "Dell"

    def test_laptop_with_minimal_fields(self):
        """Test creating laptop with only required fields."""
        laptop = Laptop(
            product_name="Generic Laptop",
            price=599.99,
            brand="Generic",
            url="https://example.com/laptop",
        )
        assert laptop.product_name == "Generic Laptop"
        assert laptop.price == 599.99
        assert laptop.rating is None
        assert laptop.review_count == 0

    def test_invalid_price_negative(self):
        """Test that negative prices are rejected."""
        with pytest.raises(ValueError):
            Laptop(
                product_name="Test",
                price=-100.0,
                brand="Test",
                url="https://example.com",
            )

    def test_invalid_rating_above_5(self):
        """Test that ratings above 5 are rejected."""
        with pytest.raises(ValueError):
            Laptop(
                product_name="Test",
                price=100.0,
                rating=5.5,
                brand="Test",
                url="https://example.com",
            )

    def test_invalid_rating_below_0(self):
        """Test that negative ratings are rejected."""
        with pytest.raises(ValueError):
            Laptop(
                product_name="Test",
                price=100.0,
                rating=-1.0,
                brand="Test",
                url="https://example.com",
            )

    def test_missing_required_field(self):
        """Test that missing required fields raise errors."""
        with pytest.raises(ValueError):
            Laptop(
                product_name="Test",
                # price is missing
                brand="Test",
                url="https://example.com",
            )

    def test_empty_product_name(self):
        """Test that empty product names are rejected."""
        with pytest.raises(ValueError):
            Laptop(
                product_name="",
                price=100.0,
                brand="Test",
                url="https://example.com",
            )

    def test_model_serialization(self, sample_laptop_dto: Laptop):
        """Test model serialization to dictionary."""
        data = sample_laptop_dto.model_dump()
        assert isinstance(data, dict)
        assert data["product_name"] == "Dell XPS 13"
        assert data["price"] == 999.99


class TestLaptopValidation:
    """Tests for validation utilities."""

    def test_valid_review_count(self, sample_laptop_dto: Laptop):
        """Test valid review count."""
        assert sample_laptop_dto.review_count >= 0

    def test_review_count_zero_allowed(self):
        """Test that zero reviews are allowed."""
        laptop = Laptop(
            product_name="New Product",
            price=500.0,
            review_count=0,
            brand="Brand",
            url="https://example.com",
        )
        assert laptop.review_count == 0
