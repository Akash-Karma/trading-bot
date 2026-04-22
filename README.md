# Binance Futures Testnet Trading Bot

A clean, production-style Python CLI for placing orders on the Binance USDT-M Futures Testnet.

---

## Project Structure

```
trading_bot/
├── main.py           # CLI entry point (argparse subcommands)
├── client.py         # Binance REST API client (signing, HTTP, error handling)
├── validators.py     # Input validation (no network required)
├── output.py         # Console pretty-printing
├── logger_config.py  # Rotating file + console logging setup
├── tests.py          # Unit tests (pytest, no network)
├── requirements.txt
└── logs/
    └── trading_bot.log   (created at runtime)
```

---

## Setup

### 1. Get Testnet Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with GitHub
3. Generate API credentials under **API Key**
4. Note: testnet accounts start with pre-loaded virtual funds

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Credentials

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

Or pass them as flags on every command (see below).

---

## Usage

All commands are run from inside the `trading_bot/` directory.

### Place a MARKET Order

```bash
# BUY 0.01 BTC at market price
python main.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# SELL 0.1 ETH at market price
python main.py place --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

### Place a LIMIT Order

```bash
# BUY 0.01 BTC at $60,000
python main.py place --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000

# SELL 0.5 ETH at $3,500
python main.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 3500
```

### Check Account Balances

```bash
python main.py account
```

### Query an Order

```bash
python main.py query --symbol BTCUSDT --order-id 123456789
```

### Cancel an Order

```bash
python main.py cancel --symbol BTCUSDT --order-id 123456789
```

### Inline Credentials (alternative to env vars)

```bash
python main.py --api-key KEY --api-secret SECRET place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

---

## Sample Output

```
════════════════════════════════════════════════════════
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : LIMIT
  Quantity   : 0.01
  Price      : 60000.0
════════════════════════════════════════════════════════

════════════════════════════════════════════════════════
  ORDER RESPONSE
────────────────────────────────────────────────────────
  Order ID       : 3839157648
  Client Ord ID  : web_abc123
  Symbol         : BTCUSDT
  Side           : BUY
  Type           : LIMIT
  Status         : NEW
  Orig Qty       : 0.01
  Avg Price      : 60000.0
  Time in Force  : GTC
════════════════════════════════════════════════════════

  ✅  Order 3839157648 placed successfully.
```

---

## Logging

Every API request, response, and error is written to `logs/trading_bot.log`:

```
2025-01-15T10:32:01 | DEBUG    | trading_bot.client  | → POST /fapi/v1/order  params={symbol: BTCUSDT, side: BUY, ...}
2025-01-15T10:32:01 | DEBUG    | trading_bot.client  | ← HTTP 200  body={"orderId": 3839157648, ...}
2025-01-15T10:32:01 | INFO     | trading_bot.client  | Order placed successfully | orderId=3839157648 status=NEW
```

The log file rotates at 5 MB and keeps 3 backups.

---

## Running Tests

```bash
cd trading_bot
python -m pytest tests.py -v
```

All 11 tests run without a network connection.

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing API credentials | Prints guidance, exits with code 1 |
| Invalid CLI input (bad side, zero qty, etc.) | Prints specific error, exits with code 2 |
| Binance API error (e.g. -2019 insufficient margin) | Prints API error code + message |
| Network / timeout | Prints human-readable message |
| Unexpected exception | Logs full traceback, prints message |
