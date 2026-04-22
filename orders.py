import logging

from .client import BinanceClient

logger = logging.getLogger("trading_bot.orders")


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    """Place a MARKET order."""
    logger.info(f"Market order request | {side} {quantity} {symbol}")
    response = client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )
    logger.info(f"Market order response | orderId={response.get('orderId')} status={response.get('status')}")
    return response


def place_limit_order(
    client: BinanceClient, symbol: str, side: str, quantity: float, price: float
) -> dict:
    """Place a LIMIT order (GTC time-in-force)."""
    logger.info(f"Limit order request | {side} {quantity} {symbol} @ {price}")
    response = client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",
    )
    logger.info(f"Limit order response | orderId={response.get('orderId')} status={response.get('status')}")
    return response


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict:
    """Place a STOP (Stop-Limit) order — bonus order type."""
    logger.info(
        f"Stop-Limit order request | {side} {quantity} {symbol} stopPrice={stop_price} limitPrice={price}"
    )
    response = client.place_order(
        symbol=symbol,
        side=side,
        type="STOP_LOSS_LIMIT",
        quantity=quantity,
        price=price,
        stopPrice=stop_price,
        timeInForce="GTC",
    )
    logger.info(
        f"Stop-Limit order response | orderId={response.get('orderId')} status={response.get('status')}"
    )
    return response


def format_order_response(response: dict) -> str:
    """Return a human-readable summary of the order response."""
    lines = [
        "─" * 50,
        "  ORDER RESPONSE",
        "─" * 50,
        f"  Order ID    : {response.get('orderId', 'N/A')}",
        f"  Symbol      : {response.get('symbol', 'N/A')}",
        f"  Side        : {response.get('side', 'N/A')}",
        f"  Type        : {response.get('type', 'N/A')}",
        f"  Status      : {response.get('status', 'N/A')}",
        f"  Quantity    : {response.get('origQty', 'N/A')}",
        f"  Executed Qty: {response.get('executedQty', 'N/A')}",
        f"  Avg Price   : {response.get('avgPrice', response.get('price', 'N/A'))}",
        "─" * 50,
    ]
    return "\n".join(lines)
