# 🤖 Binance Futures Testnet Trading Bot

A clean, production-style Python CLI application for placing orders on Binance Futures Testnet (USDT-M).

---

## Features

- ✅ Market and Limit orders (BUY / SELL)
- ✅ **Bonus:** Stop-Limit orders
- ✅ Input validation with clear error messages
- ✅ Structured logging (file + console)
- ✅ Clean separation: `client.py` / `orders.py` / `validators.py` / `cli.py`
- ✅ Full exception handling (API errors, network failures, bad input)

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logging setup
│   └── cli.py             # CLI entry point (argparse)
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── .env.example
├── requirements.txt
└── README.md
```

---

## Setup Steps

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in (you can use a GitHub account)
3. Click **API Management** → Generate a new key pair
4. Copy your **API Key** and **Secret Key**

### 2. Clone / Download the Project

```bash
git clone https://github.com/YOUR_USERNAME/trading-bot.git
cd trading_bot
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## How to Run

All commands are run from the `trading_bot/` root directory.

### Place a MARKET Order

```bash
# BUY 0.01 BTC at market price
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# SELL 0.01 BTC at market price
python -m bot.cli --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### Place a LIMIT Order

```bash
# SELL 0.01 BTC when price reaches 60000
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000

# BUY 0.01 BTC at 55000
python -m bot.cli --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 55000
```

### Place a STOP-LIMIT Order (Bonus)

```bash
# Trigger a SELL when price drops to 58000, with a limit at 57900
python -m bot.cli --symbol BTCUSDT --side SELL --type STOP --quantity 0.01 --stop-price 58000 --price 57900
```

---

## Sample Output

```
──────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
──────────────────────────────────────────────────
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.01
──────────────────────────────────────────────────

──────────────────────────────────────────────────
  ORDER RESPONSE
──────────────────────────────────────────────────
  Order ID    : 3928471
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Quantity    : 0.01
  Executed Qty: 0.01
  Avg Price   : 57842.30
──────────────────────────────────────────────────

✅  Order placed successfully! Log saved to: logs/trading_bot_20250710.log
```

---

## Logging

Logs are saved to `logs/trading_bot_YYYYMMDD.log`.

- **Console**: INFO level and above (clean summaries)
- **File**: DEBUG level and above (full request/response details, with signature masked)

Sample log files are provided in `logs/` directory.

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing `.env` credentials | Clear error + exit |
| Invalid symbol/side/type | ValidationError with message |
| Missing price for LIMIT | ValidationError |
| Binance API error (e.g., -1121) | Prints error code + message |
| Network / timeout failure | Prints friendly message |
| Unexpected exceptions | Logged with full traceback |

---

## Assumptions

- Testnet base URL: `https://testnet.binancefuture.com`
- LIMIT orders use `timeInForce=GTC` (Good Till Cancelled)
- No `python-binance` library used — direct REST calls via `requests` for full transparency
- API keys are stored in a `.env` file (never hardcoded)
- Quantity precision must match symbol rules on testnet (e.g., 0.001 for BTCUSDT)

---

## Dependencies

```
requests>=2.31.0
python-dotenv>=1.0.0
```
