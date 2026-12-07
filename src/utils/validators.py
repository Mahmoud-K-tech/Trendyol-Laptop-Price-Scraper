"""
Data validation utilities.

Provides type-safe validation for scraped data.
"""

from typing import Optional

from src.exceptions import ValidationException


def validate_price(price: str) -> float:
    """
    Validate and convert price string to float.

    Args:
        price: Price string potentially containing currency symbols.

    Returns:
        Numeric price value.

    Raises:
        ValidationException: If price cannot be converted.
    """
    try:
        # Remove currency symbols and whitespace
        cleaned = price.replace("₺", "").replace("TL", "").strip()

        if "." in cleaned and "," in cleaned:
            # Turkish format: "." is a thousands separator, "," is the decimal separator
            cleaned = cleaned.replace(".", "").replace(",", ".")
        elif "," in cleaned:
            # Comma used as the decimal separator
            cleaned = cleaned.replace(",", ".")
        # else: a lone "." is already a valid decimal separator

        numeric_price = float(cleaned)

        if numeric_price < 0:
            raise ValueError("Price cannot be negative")

        return numeric_price
    except (ValueError, AttributeError) as error:
        raise ValidationException(f"Invalid price format: {price}") from error


def validate_rating(rating: Optional[str]) -> Optional[float]:
    """
    Validate and convert rating string to float.

    Args:
        rating: Rating string.

    Returns:
        Numeric rating value or None if invalid.
    """
    if not rating:
        return None

    try:
        numeric_rating = float(rating.strip())
        if not 0 <= numeric_rating <= 5:
            return None
        return numeric_rating
    except (ValueError, AttributeError):
        return None


def validate_url(url: str) -> bool:
    """
    Validate URL format.

    Args:
        url: URL to validate.

    Returns:
        True if valid URL, False otherwise.
    """
    return url.startswith("http")
