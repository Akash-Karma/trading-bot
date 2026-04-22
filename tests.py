"""
Unit tests for the trading bot — no network calls required.
Run with:  python -m pytest tests.py -v
"""

import pytest

from validators import ValidationError, validate_order_params


class TestValidateOrderParams:

    # ── Happy paths ────────────────────────────────────────────────────

    def test_market_buy(self):
        s, side, otype, qty, price = validate_order_params("btcusdt", "buy", "market", "0.01", None)
        assert s == "BTCUSDT"
        assert side == "BUY"
        assert otype == "MARKET"
        assert qty == 0.01
        assert price is None

    def test_limit_sell(self):
        s, side, otype, qty, price = validate_order_params("ETHUSDT", "SELL", "LIMIT", 0.5, "3500.5")
        assert side == "SELL"
        assert otype == "LIMIT"
        assert price == 3500.5

    def test_symbol_normalised_to_upper(self):
        s, *_ = validate_order_params("ethusdt", "buy", "market", 1, None)
        assert s == "ETHUSDT"

    def test_price_ignored_for_market(self):
        # Extra price should not raise
        _, _, otype, _, price = validate_order_params("BTCUSDT", "BUY", "MARKET", 1, 99999)
        assert otype == "MARKET"
        assert price is None  # not returned for MARKET

    # ── Validation errors ──────────────────────────────────────────────

    def test_empty_symbol_raises(self):
        with pytest.raises(ValidationError, match="symbol"):
            validate_order_params("", "BUY", "MARKET", 1, None)

    def test_invalid_side_raises(self):
        with pytest.raises(ValidationError, match="side"):
            validate_order_params("BTCUSDT", "LONG", "MARKET", 1, None)

    def test_invalid_order_type_raises(self):
        with pytest.raises(ValidationError, match="order_type"):
            validate_order_params("BTCUSDT", "BUY", "STOP", 1, None)

    def test_zero_quantity_raises(self):
        with pytest.raises(ValidationError, match="quantity"):
            validate_order_params("BTCUSDT", "BUY", "MARKET", 0, None)

    def test_negative_quantity_raises(self):
        with pytest.raises(ValidationError, match="quantity"):
            validate_order_params("BTCUSDT", "BUY", "MARKET", -1, None)

    def test_non_numeric_quantity_raises(self):
        with pytest.raises(ValidationError, match="quantity"):
            validate_order_params("BTCUSDT", "BUY", "MARKET", "abc", None)

    def test_limit_without_price_raises(self):
        with pytest.raises(ValidationError, match="price"):
            validate_order_params("BTCUSDT", "BUY", "LIMIT", 1, None)

    def test_limit_with_zero_price_raises(self):
        with pytest.raises(ValidationError, match="price"):
            validate_order_params("BTCUSDT", "BUY", "LIMIT", 1, 0)

    def test_limit_with_negative_price_raises(self):
        with pytest.raises(ValidationError, match="price"):
            validate_order_params("BTCUSDT", "BUY", "LIMIT", 1, -100)

    def test_symbol_with_special_chars_raises(self):
        with pytest.raises(ValidationError, match="symbol"):
            validate_order_params("BTC/USDT", "BUY", "MARKET", 1, None)
