"""
Unit tests for web page parsers.

Tests data extraction and validation from HTML responses using mocks.
These mocks mirror the real contract of a Scrapy ``Response`` object:
``.css(...)`` and ``.xpath(...)`` return a selector-like object exposing
``.get()`` / ``.getall()``.
"""

from unittest.mock import Mock

import pytest

from src.scrapers.parsers import TrendyolLaptopParser
from src.exceptions import ValidationException


def _selector(get_value=None, getall_value=None):
    """Build a Mock that behaves like a Scrapy SelectorList."""
    sel = Mock()
    sel.get.return_value = get_value
    sel.getall.return_value = getall_value if getall_value is not None else []
    return sel


class TestTrendyolLaptopParser:
    """Tests for Trendyol laptop parser."""

    @pytest.fixture
    def parser(self) -> TrendyolLaptopParser:
        """Provide parser instance."""
        return TrendyolLaptopParser()

    def test_parse_list_page_success(self, parser: TrendyolLaptopParser):
        """Test successfully parsing product list."""
        mock_response = Mock()
        mock_response.css.return_value = _selector(
            getall_value=["/product-p-123", "/other-page", "/product-p-456"]
        )
        mock_response.urljoin.side_effect = lambda href: f"https://trendyol.com{href}"

        products = parser.parse_list_page(mock_response)

        urls = [p["url"] for p in products]
        assert "https://trendyol.com/product-p-123" in urls
        assert "https://trendyol.com/product-p-456" in urls
        assert "https://trendyol.com/other-page" not in urls

    def test_parse_list_page_empty(self, parser: TrendyolLaptopParser):
        """Test parsing empty product list."""
        mock_response = Mock()
        mock_response.css.return_value = _selector(getall_value=[])

        products = parser.parse_list_page(mock_response)

        assert len(products) == 0

    def test_parse_product_page_success_meta_tags(self, parser: TrendyolLaptopParser):
        """Test extracting product details from Open Graph / meta tags."""
        mock_response = Mock()
        mock_response.url = "https://trendyol.com/product/123"

        def xpath_side_effect(expr: str):
            if 'property="og:title"' in expr:
                return _selector(get_value="Dell XPS 13")
            if 'property="product:price:amount"' in expr:
                return _selector(get_value="999.99")
            if 'type="application/ld+json"' in expr:
                return _selector(getall_value=[])
            return _selector(get_value=None)

        mock_response.xpath.side_effect = xpath_side_effect
        mock_response.css.return_value = _selector(get_value=None)

        item = parser.parse_product_page(mock_response)

        assert item["product_name"] == "Dell XPS 13"
        assert item["price"] == 999.99
        assert item["url"] == "https://trendyol.com/product/123"

    def test_parse_product_page_falls_back_to_css(self, parser: TrendyolLaptopParser):
        """When meta tags and JSON-LD are absent, fall back to CSS selectors."""
        mock_response = Mock()
        mock_response.url = "https://trendyol.com/product/456"
        mock_response.xpath.return_value = _selector(get_value=None, getall_value=[])

        def css_side_effect(selector: str):
            if "pr-new-br" in selector:
                return _selector(get_value="Lenovo IdeaPad")
            if "prc-dsc" in selector:
                return _selector(get_value="4.299,00 TL")
            return _selector(get_value=None)

        mock_response.css.side_effect = css_side_effect

        item = parser.parse_product_page(mock_response)

        assert item["product_name"] == "Lenovo IdeaPad"
        assert item["price"] == 4299.00

    def test_parse_product_page_missing_name_raises(self, parser: TrendyolLaptopParser):
        """Test parser raises a ValidationException when no product name is found."""
        mock_response = Mock()
        mock_response.url = "https://trendyol.com/product/789"
        mock_response.xpath.return_value = _selector(get_value=None, getall_value=[])
        mock_response.css.return_value = _selector(get_value=None)

        with pytest.raises(ValidationException):
            parser.parse_product_page(mock_response)
