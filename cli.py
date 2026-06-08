#!/usr/bin/env python3
"""
cli.py — Binance Futures Testnet Trading Bot CLI
Usage examples in README.md
"""

import argparse
import os
import sys

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("cli")

BANNER = r"""
╔══════════════════════════════════════════════╗
║   Binance Futures Testnet  |  Trading Bot    ║
║           Primetrade.ai Assessment           ║
╚══════════════════════════════════════════════╝
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  # Stop-Limit BUY (bonus)
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64800
        """,
    )

    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type", help="MARKET, LIMIT, or STOP_LIMIT")
    parser.add_argument("--quantity",   required=True,  help="Order quantity")
    parser.add_argument("--price",      required=False, default=None, help="Limit price (required for LIMIT/STOP_LIMIT)")
    parser.add_argument("--stop-price", required=False, default=None, dest="stop_price", help="Stop trigger price (required for STOP_LIMIT)")
    parser.add_argument("--tif",        required=False, default="GTC", help="Time-in-Force: GTC (default), IOC, FOK")

    # API credentials — prefer env vars, fallback to CLI flags
    parser.add_argument("--api-key",    required=False, default=None, help="Binance API key (or set BINANCE_API_KEY env var)")
    parser.add_argument("--api-secret", required=False, default=None, help="Binance API secret (or set BINANCE_API_SECRET env var)")

    return parser


def resolve_credentials(args) -> tuple[str, str]:
    api_key    = args.api_key    or os.environ.get("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.environ.get("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print("\n[ERROR] API credentials missing.")
        print("  Set environment variables BINANCE_API_KEY and BINANCE_API_SECRET, or pass --api-key / --api-secret.\n")
        sys.exit(1)

    return api_key, api_secret


def main():
    print(BANNER)
    parser = build_parser()
    args = parser.parse_args()

    # ── Validate inputs ────────────────────────────────────────────────
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)
        price      = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"\n[VALIDATION ERROR] {exc}\n")
        parser.print_help()
        sys.exit(1)

    # ── Resolve credentials ────────────────────────────────────────────
    api_key, api_secret = resolve_credentials(args)
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    # ── Dispatch order ─────────────────────────────────────────────────
    logger.info(
        "Order request | symbol=%s side=%s type=%s qty=%s price=%s stop_price=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    try:
        if order_type == "MARKET":
            place_market_order(client, symbol, side, quantity)

        elif order_type == "LIMIT":
            place_limit_order(client, symbol, side, quantity, price, time_in_force=args.tif)

        elif order_type == "STOP_LIMIT":
            place_stop_limit_order(client, symbol, side, quantity, price, stop_price, time_in_force=args.tif)

    except BinanceAPIError:
        sys.exit(1)
    except (ConnectionError, TimeoutError) as exc:
        print(f"\n[NETWORK ERROR] {exc}\n")
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unhandled exception: %s", exc)
        print(f"\n[FATAL ERROR] {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
