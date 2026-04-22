"""
Input validation for order parameters.
Centralises all validation so both the CLI and any future UI reuse it.
"""

from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    """Raised when user-supplied order parameters fail validation."""


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None,
) -> tuple[str, str, str, float, float | None]:
    """
    Validate and normalise order parameters.

    Returns:
        (symbol, side, order_type, quantity, price)  — all normalised.

    Raises:
        ValidationError on any invalid input.
    """
    # Symbol
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValidationError(f"symbol '{symbol}' contains invalid characters.")

    # Side
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"side must be one of {sorted(VALID_SIDES)}, got '{side}'.")

    # Order type
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"order_type must be one of {sorted(VALID_ORDER_TYPES)}, got '{order_type}'.")

    # Quantity
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"quantity must be a positive number, got '{quantity}'.")
    if quantity <= 0:
        raise ValidationError(f"quantity must be > 0, got {quantity}.")

    # Price
    parsed_price: float | None = None
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders.")
        try:
            parsed_price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"price must be a positive number, got '{price}'.")
        if parsed_price <= 0:
            raise ValidationError(f"price must be > 0, got {parsed_price}.")
    elif price is not None:
        # Silently ignore price for MARKET orders (just warn)
        pass

    return symbol, side, order_type, quantity, parsed_price
