"""
validators.py
-------------
Provides robust validation logic for Binance Futures order parameters.
Includes validations for:
- symbol (uppercase, alphanumeric, e.g., BTCUSDT)
- side (BUY or SELL, case-insensitive check and normalization)
- type (MARKET or LIMIT, case-insensitive check and normalization)
- quantity (must be positive float > 0)
- price (must be positive float > 0 for LIMIT orders)
"""

import re
from typing import Optional


class ValidationError(ValueError):
    """Exception raised when an order parameter fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate the trading symbol.

    Args:
        symbol: The trading pair symbol (e.g. 'BTCUSDT').

    Returns:
        The validated and normalized uppercase symbol string.

    Raises:
        ValidationError: If symbol is empty or doesn't match expected pattern.
    """
    if not symbol:
        raise ValidationError("Symbol is required and cannot be empty.")
    
    cleaned_symbol = symbol.strip().upper()
    
    # Binance Futures symbols are typically alphanumeric and uppercase, e.g., BTCUSDT, ETHUSDT.
    # Pattern: uppercase letter/number, 3 to 20 characters
    if not re.match(r"^[A-Z0-9]{3,20}$", cleaned_symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Symbol must be alphanumeric, "
            f"uppercase, and between 3 to 20 characters (e.g., 'BTCUSDT')."
        )
        
    return cleaned_symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side: The order direction ('BUY' or 'SELL').

    Returns:
        The validated and normalized uppercase side ('BUY' or 'SELL').

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    if not side:
        raise ValidationError("Order side is required.")
        
    cleaned_side = side.strip().upper()
    if cleaned_side not in ("BUY", "SELL"):
        raise ValidationError(
            f"Invalid order side '{side}'. Must be either 'BUY' or 'SELL' (case-insensitive)."
        )
        
    return cleaned_side


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type: The order execution type ('MARKET' or 'LIMIT').

    Returns:
        The validated and normalized uppercase type ('MARKET' or 'LIMIT').

    Raises:
        ValidationError: If type is not MARKET or LIMIT.
    """
    if not order_type:
        raise ValidationError("Order type is required.")
        
    cleaned_type = order_type.strip().upper()
    if cleaned_type not in ("MARKET", "LIMIT"):
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be either 'MARKET' or 'LIMIT' (case-insensitive)."
        )
        
    return cleaned_type


def validate_quantity(quantity_str: str) -> float:
    """
    Validate the order quantity.

    Args:
        quantity_str: The raw quantity as a string.

    Returns:
        The validated quantity as a positive float.

    Raises:
        ValidationError: If quantity is empty, not a valid number, or <= 0.
    """
    if not quantity_str:
        raise ValidationError("Quantity is required.")
        
    try:
        quantity = float(quantity_str)
    except ValueError:
        raise ValidationError(f"Invalid quantity '{quantity_str}'. Quantity must be a valid numeric value.")
        
    if quantity <= 0:
        raise ValidationError(f"Invalid quantity '{quantity}'. Quantity must be strictly greater than 0.")
        
    return quantity


def validate_price(price_str: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate the order price.

    Args:
        price_str: The raw price as a string (or None).
        order_type: The validated order type ('MARKET' or 'LIMIT').

    Returns:
        A positive float price for LIMIT orders, or None for MARKET orders.

    Raises:
        ValidationError: If price is required (LIMIT) but missing, not a valid number, or <= 0.
    """
    normalized_type = order_type.upper()
    
    if normalized_type == "MARKET":
        if price_str and price_str.strip():
            # A price was provided for a MARKET order. We'll ignore it, but log a warning or just inform.
            pass
        return None

    # For LIMIT order, price is strictly required
    if not price_str or not price_str.strip():
        raise ValidationError("Price is required for LIMIT orders.")
        
    try:
        price = float(price_str)
    except ValueError:
        raise ValidationError(f"Invalid price '{price_str}'. Price must be a valid numeric value.")
        
    if price <= 0:
        raise ValidationError(f"Invalid price '{price}'. Price must be strictly greater than 0.")
        
    return price
