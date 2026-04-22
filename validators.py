import logging

logger = logging.getLogger("trading_bot.validators")

VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET", "STOP", "STOP_LOSS_LIMIT"}
VALID_SIDES = {"BUY", "SELL"}


class ValidationError(Exception):
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol or not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Must be alphanumeric (e.g., BTCUSDT).")
    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}.")
    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> float:
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Got: {qty}")
    logger.debug(f"Quantity validated: {qty}")
    return qty


def validate_price(price: str) -> float:
    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValidationError(f"Price must be greater than 0. Got: {p}")
    logger.debug(f"Price validated: {p}")
    return p


def validate_stop_price(stop_price: str) -> float:
    return validate_price(stop_price)


def validate_order_params(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Full validation of all order parameters."""
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(str(quantity))

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        price = validate_price(str(price))

    if order_type == "STOP":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP orders.")
        if price is None:
            raise ValidationError("Limit price is required for STOP (Stop-Limit) orders.")
        stop_price = validate_stop_price(str(stop_price))
        price = validate_price(str(price))

    logger.info(
        f"Validation passed | symbol={symbol} side={side} type={order_type} qty={quantity}"
        + (f" price={price}" if price else "")
        + (f" stop_price={stop_price}" if stop_price else "")
    )

    return symbol, side, order_type, quantity, price, stop_price
