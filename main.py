#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot — CLI Entry Point

Usage examples
--------------
Place a MARKET BUY:
    python main.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Place a LIMIT SELL:
    python main.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500

Check account balance:
    python main.py account

Environment variables (or pass via flags):
    BINANCE_API_KEY     your testnet API key
    BINANCE_API_SECRET  your testnet API secret
"""

import argparse
import logging
import os
import sys

from client import BinanceAPIError, BinanceFuturesClient
from logger_config import setup_logging
from output import print_failure, print_order_response, print_order_summary, print_success
from validators import ValidationError, validate_order_params

setup_logging()
logger = logging.getLogger("trading_bot.main")


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _get_client(args: argparse.Namespace) -> BinanceFuturesClient:
    api_key = getattr(args, "api_key", None) or os.environ.get("BINANCE_API_KEY", "")
    api_secret = getattr(args, "api_secret", None) or os.environ.get("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print(
            "\n  ⚠️  API credentials missing.\n"
            "  Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables,\n"
            "  or pass --api-key / --api-secret flags.\n"
        )
        sys.exit(1)

    return BinanceFuturesClient(api_key=api_key, api_secret=api_secret)


# ──────────────────────────────────────────────────────────────────────────────
# Command handlers
# ──────────────────────────────────────────────────────────────────────────────

def cmd_place(args: argparse.Namespace) -> int:
    """Validate inputs, place the order, print results."""
    try:
        symbol, side, order_type, quantity, price = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.warning("Validation error: %s", exc)
        print_failure(str(exc))
        return 2

    print_order_summary(symbol, side, order_type, quantity, price)

    client = _get_client(args)

    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except BinanceAPIError as exc:
        logger.error("API error placing order: %s", exc)
        print_failure(str(exc))
        return 1
    except (ConnectionError, TimeoutError) as exc:
        logger.error("Network error: %s", exc)
        print_failure(str(exc))
        return 1
    except Exception as exc:
        logger.exception("Unexpected error placing order: %s", exc)
        print_failure(f"Unexpected error: {exc}")
        return 1

    print_order_response(response)
    print_success(response.get("orderId", "N/A"))
    return 0


def cmd_account(args: argparse.Namespace) -> int:
    """Fetch and display account balances."""
    client = _get_client(args)
    try:
        account = client.get_account()
    except BinanceAPIError as exc:
        logger.error("API error fetching account: %s", exc)
        print_failure(str(exc))
        return 1
    except (ConnectionError, TimeoutError) as exc:
        logger.error("Network error: %s", exc)
        print_failure(str(exc))
        return 1

    assets = [a for a in account.get("assets", []) if float(a.get("walletBalance", 0)) > 0]
    print("\n  ── Account Balances ────────────────────────────────")
    if assets:
        for a in assets:
            print(f"  {a['asset']:<8} wallet={a['walletBalance']}  unrealised PnL={a['unrealizedProfit']}")
    else:
        print("  (no non-zero balances found)")
    print()
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    """Query order status by orderId."""
    client = _get_client(args)
    try:
        response = client.get_order(symbol=args.symbol.upper(), order_id=args.order_id)
    except BinanceAPIError as exc:
        logger.error("API error querying order: %s", exc)
        print_failure(str(exc))
        return 1

    print_order_response(response)
    return 0


def cmd_cancel(args: argparse.Namespace) -> int:
    """Cancel an open order."""
    client = _get_client(args)
    try:
        response = client.cancel_order(symbol=args.symbol.upper(), order_id=args.order_id)
    except BinanceAPIError as exc:
        logger.error("API error cancelling order: %s", exc)
        print_failure(str(exc))
        return 1

    print(f"\n  Order {response.get('orderId')} cancelled.  Status: {response.get('status')}\n")
    return 0


# ──────────────────────────────────────────────────────────────────────────────
# Argument parser
# ──────────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Global credential flags (optional — env vars preferred)
    parser.add_argument("--api-key",    dest="api_key",    metavar="KEY",    help="Binance testnet API key (or set BINANCE_API_KEY)")
    parser.add_argument("--api-secret", dest="api_secret", metavar="SECRET", help="Binance testnet API secret (or set BINANCE_API_SECRET)")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # ── place ──────────────────────────────────────────────────────────
    place_p = subparsers.add_parser("place", help="Place a new order")
    place_p.add_argument("--symbol",   required=True,          help="Trading pair, e.g. BTCUSDT")
    place_p.add_argument("--side",     required=True,          choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    place_p.add_argument("--type",     required=True,          choices=["MARKET", "LIMIT", "market", "limit"], metavar="TYPE", help="MARKET or LIMIT")
    place_p.add_argument("--quantity", required=True, type=float, help="Contract quantity")
    place_p.add_argument("--price",    required=False, type=float, default=None, help="Limit price (required for LIMIT orders)")
    place_p.set_defaults(func=cmd_place)

    # ── account ────────────────────────────────────────────────────────
    account_p = subparsers.add_parser("account", help="Show account balances")
    account_p.set_defaults(func=cmd_account)

    # ── query ──────────────────────────────────────────────────────────
    query_p = subparsers.add_parser("query", help="Query order status")
    query_p.add_argument("--symbol",   required=True, help="Trading pair")
    query_p.add_argument("--order-id", required=True, type=int, dest="order_id", help="Order ID")
    query_p.set_defaults(func=cmd_query)

    # ── cancel ─────────────────────────────────────────────────────────
    cancel_p = subparsers.add_parser("cancel", help="Cancel an open order")
    cancel_p.add_argument("--symbol",   required=True, help="Trading pair")
    cancel_p.add_argument("--order-id", required=True, type=int, dest="order_id", help="Order ID")
    cancel_p.set_defaults(func=cmd_cancel)

    return parser


# ──────────────────────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
