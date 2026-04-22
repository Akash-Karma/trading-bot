"""
Console output formatting for order summaries and responses.
"""

from __future__ import annotations


def _sep(char: str = "─", width: int = 52) -> str:
    return char * width


def print_order_summary(symbol: str, side: str, order_type: str, quantity: float, price: float | None) -> None:
    """Print the order request before it is sent."""
    print()
    print(_sep("═"))
    print("  ORDER REQUEST SUMMARY")
    print(_sep())
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price is not None:
        print(f"  Price      : {price}")
    print(_sep("═"))
    print()


def print_order_response(response: dict) -> None:
    """Pretty-print the key fields from a Binance order response."""
    print(_sep("═"))
    print("  ORDER RESPONSE")
    print(_sep())

    fields = [
        ("Order ID",      response.get("orderId")),
        ("Client Ord ID", response.get("clientOrderId")),
        ("Symbol",        response.get("symbol")),
        ("Side",          response.get("side")),
        ("Type",          response.get("type")),
        ("Status",        response.get("status")),
        ("Orig Qty",      response.get("origQty")),
        ("Executed Qty",  response.get("executedQty")),
        ("Avg Price",     response.get("avgPrice") or response.get("price")),
        ("Time in Force", response.get("timeInForce")),
    ]

    for label, value in fields:
        if value not in (None, "", "0", "0.00000000"):
            print(f"  {label:<15}: {value}")

    print(_sep("═"))


def print_success(order_id: int | str) -> None:
    print(f"\n  ✅  Order {order_id} placed successfully.\n")


def print_failure(error: str) -> None:
    print(f"\n  ❌  Order failed: {error}\n")
