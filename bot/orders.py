from typing import Any, Dict, Optional

from .client import BinanceClient, BinanceAPIError
from .logging_config import setup_logger

logger = setup_logger("orders")


def _print_order_result(response: Dict[str, Any]) -> None:
    """Pretty-print the key fields of an order response."""
    print("\n" + "=" * 50)
    print("  ORDER PLACED SUCCESSFULLY ✓")
    print("=" * 50)
    print(f"  Order ID    : {response.get('orderId', 'N/A')}")
    print(f"  Symbol      : {response.get('symbol', 'N/A')}")
    print(f"  Side        : {response.get('side', 'N/A')}")
    print(f"  Type        : {response.get('type', 'N/A')}")
    print(f"  Status      : {response.get('status', 'N/A')}")
    print(f"  Orig Qty    : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty: {response.get('executedQty', 'N/A')}")
    avg_price = response.get("avgPrice") or response.get("price", "N/A")
    print(f"  Avg Price   : {avg_price}")
    print("=" * 50 + "\n")


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """Place a MARKET order on Binance Futures Testnet."""
    params = dict(symbol=symbol, side=side, type="MARKET", quantity=quantity)

    logger.info(
        "Placing MARKET order | symbol=%s side=%s qty=%s",
        symbol, side, quantity,
    )
    print(f"\n[REQUEST] MARKET {side} {quantity} {symbol}")

    try:
        response = client.new_order(**params)
        logger.info("MARKET order success | orderId=%s status=%s", response.get("orderId"), response.get("status"))
        _print_order_result(response)
        return response
    except BinanceAPIError as exc:
        logger.error("MARKET order failed | %s", exc)
        print(f"\n[FAILED] {exc}")
        raise
    except Exception as exc:
        logger.exception("Unexpected error placing MARKET order: %s", exc)
        print(f"\n[ERROR] Unexpected error: {exc}")
        raise


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """Place a LIMIT order on Binance Futures Testnet."""
    params = dict(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce=time_in_force,
    )

    logger.info(
        "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )
    print(f"\n[REQUEST] LIMIT {side} {quantity} {symbol} @ {price} (TIF: {time_in_force})")

    try:
        response = client.new_order(**params)
        logger.info("LIMIT order success | orderId=%s status=%s", response.get("orderId"), response.get("status"))
        _print_order_result(response)
        return response
    except BinanceAPIError as exc:
        logger.error("LIMIT order failed | %s", exc)
        print(f"\n[FAILED] {exc}")
        raise
    except Exception as exc:
        logger.exception("Unexpected error placing LIMIT order: %s", exc)
        print(f"\n[ERROR] Unexpected error: {exc}")
        raise


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """Place a STOP_LIMIT (bonus) order on Binance Futures Testnet."""
    params = dict(
        symbol=symbol,
        side=side,
        type="STOP",
        quantity=quantity,
        price=price,
        stopPrice=stop_price,
        timeInForce=time_in_force,
    )

    logger.info(
        "Placing STOP_LIMIT order | symbol=%s side=%s qty=%s price=%s stopPrice=%s",
        symbol, side, quantity, price, stop_price,
    )
    print(f"\n[REQUEST] STOP_LIMIT {side} {quantity} {symbol} @ {price} | stop trigger @ {stop_price}")

    try:
        response = client.new_order(**params)
        logger.info("STOP_LIMIT order success | orderId=%s status=%s", response.get("orderId"), response.get("status"))
        _print_order_result(response)
        return response
    except BinanceAPIError as exc:
        logger.error("STOP_LIMIT order failed | %s", exc)
        print(f"\n[FAILED] {exc}")
        raise
    except Exception as exc:
        logger.exception("Unexpected error placing STOP_LIMIT order: %s", exc)
        print(f"\n[ERROR] Unexpected error: {exc}")
        raise
