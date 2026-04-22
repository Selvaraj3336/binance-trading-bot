"""
cli.py — CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 80000
  python -m bot.cli --symbol BTCUSDT --side SELL --type STOP --quantity 0.01 --price 79000 --stop-price 79500
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from .client import BinanceAPIError, BinanceClient
from .logging_config import setup_logging
from .orders import (
    format_order_response,
    place_limit_order,
    place_market_order,
    place_stop_limit_order,
)
from .validators import ValidationError, validate_order_params


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="🤖  Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type",
                        help="Order type: MARKET | LIMIT | STOP")
    parser.add_argument("--quantity",   required=True,  help="Order quantity (e.g., 0.01)")
    parser.add_argument("--price",      required=False, help="Limit price (required for LIMIT/STOP)")
    parser.add_argument("--stop-price", required=False, dest="stop_price",
                        help="Stop trigger price (required for STOP orders)")
    return parser


def print_request_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print("\n" + "─" * 50)
    print("  ORDER REQUEST SUMMARY")
    print("─" * 50)
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price:
        print(f"  Price       : {price}")
    if stop_price:
        print(f"  Stop Price  : {stop_price}")
    print("─" * 50)


def main():
    logger, log_file = setup_logging()
    logger.info("Trading bot started")

    load_dotenv()
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n❌  ERROR: API credentials not found.")
        print("   Create a .env file with BINANCE_API_KEY and BINANCE_API_SECRET.")
        print("   See README.md for setup instructions.\n")
        logger.error("Missing API credentials. Exiting.")
        sys.exit(1)

    parser = build_parser()
    args = parser.parse_args()

    # ── Validate input ───────────────────────────────────────────────────────
    try:
        symbol, side, order_type, quantity, price, stop_price = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as e:
        print(f"\n❌  Validation Error: {e}\n")
        logger.warning(f"Validation failed: {e}")
        sys.exit(1)

    print_request_summary(symbol, side, order_type, quantity, price, stop_price)

    # ── Execute order ─────────────────────────────────────────────────────────
    try:
        client = BinanceClient(api_key, api_secret)

        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)

        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)

        elif order_type in ("STOP", "STOP_LOSS_LIMIT"):
            response = place_stop_limit_order(client, symbol, side, quantity, price, stop_price)

        else:
            print(f"\n❌  Unsupported order type: {order_type}\n")
            sys.exit(1)







        print(format_order_response(response))
        print(f"\n✅  Order placed successfully! Log saved to: {log_file}\n")
        logger.info("Order placed successfully.")

    except BinanceAPIError as e:
        print(f"\n❌  Binance API Error [{e.code}]: {e.message}\n")
        logger.error(f"BinanceAPIError: {e}")
        sys.exit(1)

    except (ConnectionError, TimeoutError) as e:
        print(f"\n❌  Network Error: {e}\n")
        logger.error(f"Network error: {e}")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌  Unexpected error: {e}\n")
        logger.exception(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
