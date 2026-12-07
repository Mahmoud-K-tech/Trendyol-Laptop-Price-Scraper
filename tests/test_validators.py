import pytest

from src.utils.validators import validate_price, validate_rating, validate_url
from src.exceptions import ValidationException


class TestPriceValidator:

    def test_valid_price_numeric(self):
        price = validate_price("999.99")
        assert price == 999.99

    def test_valid_price_with_currency(self):
        price = validate_price("999,99 ₺")
        assert price == 999.99

    def test_valid_price_with_comma(self):
        price = validate_price("1.299,99")
        assert price == 1299.99

    def test_invalid_price_non_numeric(self):
        with pytest.raises(ValidationException):
            validate_price("invalid_price")

    def test_invalid_price_negative(self):
        with pytest.raises(ValidationException):
            validate_price("-100.00")

    def test_valid_price_zero(self):
        price = validate_price("0")
        assert price == 0.0


class TestRatingValidator:

    def test_valid_rating(self):
        rating = validate_rating("4.5")
        assert rating == 4.5

    def test_valid_rating_zero(self):
        rating = validate_rating("0")
        assert rating == 0.0

    def test_valid_rating_five(self):
        rating = validate_rating("5")
        assert rating == 5.0

    def test_invalid_rating_above_5(self):
        rating = validate_rating("5.5")
        assert rating is None

    def test_invalid_rating_negative(self):
        rating = validate_rating("-1")
        assert rating is None

    def test_invalid_rating_non_numeric(self):
        rating = validate_rating("invalid")
        assert rating is None

    def test_empty_rating(self):
        rating = validate_rating("")
        assert rating is None

    def test_none_rating(self):
        rating = validate_rating(None)
        assert rating is None


class TestURLValidator:

    def test_valid_http_url(self):
        valid = validate_url("http://example.com")
        assert valid is True

    def test_valid_https_url(self):
        valid = validate_url("https://example.com/path")
        assert valid is True

    def test_invalid_relative_url(self):
        valid = validate_url("/relative/path")
        assert valid is False

    def test_invalid_no_protocol(self):
        valid = validate_url("example.com")
        assert valid is False
