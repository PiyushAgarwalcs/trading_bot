"""
orders.py
---------
Contains the core business logic to coordinate validation, client execution,
exception handling, and response parsing.
"""

from typing import Dict, Any, Optional
import requests

from binance.exceptions import BinanceAPIException, BinanceOrderException
from bot.client import BinanceFuturesClient, ConfigurationError
from bot.validators import (
    ValidationError,
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)
from bot.logging_config import get_logger

logger = get_logger(__name__)


class OrderExecutionResult:
    """
    Standardized result object representing a successful or failed order placement.
    """

    def __init__(
        self,
        success: bool,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        order_id: Optional[int] = None,
        status: Optional[str] = None,
        executed_qty: Optional[float] = None,
        avg_price: Optional[float] = None,
        error_message: Optional[str] = None,
    ):
        self.success = success
        self.symbol = symbol
        self.side = side
        self.order_type = order_type
        self.quantity = quantity
        self.price = price
        self.order_id = order_id
        self.status = status
        self.executed_qty = executed_qty
        self.avg_price = avg_price
        self.error_message = error_message

    def to_dict(self) -> Dict[str, Any]:
        """Convert the order result to a standard dictionary representation."""
        return {
            "success": self.success,
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
            "price": self.price,
            "order_id": self.order_id,
            "status": self.status,
            "executed_qty": self.executed_qty,
            "avg_price": self.avg_price,
            "error_message": self.error_message,
        }


def process_and_place_order(
    symbol_raw: str,
    side_raw: str,
    type_raw: str,
    quantity_raw: str,
    price_raw: Optional[str] = None,
) -> OrderExecutionResult:
    """
    Validates arguments, invokes order creation on the Binance Futures Client,
    handles any errors/exceptions, and returns a standardized OrderExecutionResult.

    Args:
        symbol_raw: Symbol argument from CLI.
        side_raw: Side argument from CLI.
        type_raw: Type argument from CLI.
        quantity_raw: Quantity argument from CLI.
        price_raw: Price argument from CLI (optional, required for LIMIT).

    Returns:
        An OrderExecutionResult instance containing order status or error messages.
    """
    # ── 1. Input Parameter Validation ─────────────────────────────────────────
    try:
        symbol = validate_symbol(symbol_raw)
        side = validate_side(side_raw)
        order_type = validate_order_type(type_raw)
        quantity = validate_quantity(quantity_raw)
        price = validate_price(price_raw, order_type)
        
    except ValidationError as ve:
        error_msg = str(ve)
        logger.error("Validation failed: %s", error_msg)
        return OrderExecutionResult(
            success=False,
            symbol=symbol_raw,
            side=side_raw,
            order_type=type_raw,
            quantity=0.0,
            error_message=f"Validation Error: {error_msg}",
        )

    # ── 2. Client Initialization and API Execution ───────────────────────────
    try:
        client = BinanceFuturesClient()
        
        if order_type == "MARKET":
            raw_response = client.place_market_order(
                symbol=symbol,
                side=side,
                quantity=quantity
            )
        else:  # LIMIT Order
            # Price is guaranteed to not be None here due to validate_price check
            raw_response = client.place_limit_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price  # type: ignore
            )
            
        # ── 3. Parse Success Response ─────────────────────────────────────────
        return parse_binance_response(
            response=raw_response,
            symbol=symbol,
            side=side,
            order_type=order_type,
            requested_qty=quantity,
            requested_price=price,
        )

    # ── 4. Exception and Error Handling ─────────────────────────────────────
    except ConfigurationError as ce:
        error_msg = str(ce)
        logger.critical("Configuration failure: %s", error_msg)
        return OrderExecutionResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            error_message=f"Configuration Error: {error_msg}",
        )
        
    except BinanceAPIException as bae:
        error_msg = f"Binance API Error (Code {bae.code}): {bae.message}"
        logger.error("Binance API Exception occurred: %s", error_msg)
        return OrderExecutionResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            error_message=error_msg,
        )
        
    except BinanceOrderException as boe:
        error_msg = f"Binance Order Creation Error: {boe.message}"
        logger.error("Binance Order Exception occurred: %s", error_msg)
        return OrderExecutionResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            error_message=error_msg,
        )
        
    except requests.exceptions.RequestException as re_err:
        error_msg = f"Network communication failure: {re_err}"
        logger.error("Network Exception occurred: %s", error_msg)
        return OrderExecutionResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            error_message=f"Network Error: Unable to connect to Binance Futures Testnet.",
        )
        
    except Exception as e:
        error_msg = f"Unexpected system error: {str(e)}"
        logger.exception("An unexpected error occurred during order execution: %s", e)
        return OrderExecutionResult(
            success=False,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            error_message=error_msg,
        )


def parse_binance_response(
    response: Dict[str, Any],
    symbol: str,
    side: str,
    order_type: str,
    requested_qty: float,
    requested_price: Optional[float] = None,
) -> OrderExecutionResult:
    """
    Extracts relevant values from raw Binance Futures API response.

    Args:
        response: Raw dict response from Binance Futures API.
        symbol: Validated symbol.
        side: Validated side.
        order_type: Validated order type.
        requested_qty: Quantity that was requested.
        requested_price: Price that was requested (for LIMIT orders).

    Returns:
        A successful OrderExecutionResult instance populated with response details.
    """
    order_id = response.get("orderId")
    status = response.get("status", "UNKNOWN")
    
    # Executed quantity extraction
    executed_qty_raw = response.get("executedQty", "0.0")
    try:
        executed_qty = float(executed_qty_raw)
    except ValueError:
        executed_qty = 0.0

    # Average Execution Price resolution (especially for MARKET orders)
    avg_price: Optional[float] = None
    avg_price_raw = response.get("avgPrice")
    
    if avg_price_raw:
        try:
            avg_price = float(avg_price_raw)
        except ValueError:
            pass

    # If avgPrice was not present or zero, we calculate it using cumQuote / executedQty
    if not avg_price or avg_price == 0.0:
        cum_quote_raw = response.get("cumQuote", "0.0")
        try:
            cum_quote = float(cum_quote_raw)
            if executed_qty > 0:
                avg_price = cum_quote / executed_qty
        except ValueError:
            pass
            
    # Normalize price
    price = requested_price
    price_raw = response.get("price")
    if price_raw and order_type == "LIMIT":
        try:
            price = float(price_raw)
        except ValueError:
            pass

    return OrderExecutionResult(
        success=True,
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=requested_qty,
        price=price,
        order_id=order_id,
        status=status,
        executed_qty=executed_qty,
        avg_price=avg_price if avg_price and avg_price > 0.0 else None,
    )
