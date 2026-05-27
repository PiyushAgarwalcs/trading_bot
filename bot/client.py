"""
client.py
---------
Wrapper client for the Binance USD(S)-M Futures Testnet.
Handles authentication, connection setup, and order creation calls.
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv
from binance.client import Client
from bot.logging_config import get_logger

# Load environment variables from the current or parent directory .env file
load_dotenv()

logger = get_logger(__name__)


class ConfigurationError(Exception):
    """Exception raised for environment or key configuration issues."""
    pass


class BinanceFuturesClient:
    """
    Client wrapper for placing orders on Binance Futures Testnet.
    Configures and initializes the binance.client.Client.
    """

    def __init__(self, api_key: str = "", api_secret: str = ""):
        """
        Initialize the Binance Futures Testnet Client.
        If api_key or api_secret are not provided, loads them from environment variables.
        
        Raises:
            ConfigurationError: If API credentials are not found.
        """
        # Resolve keys
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            logger.critical("Binance Futures Testnet API credentials not found in environment!")
            raise ConfigurationError(
                "API credentials missing. Please set BINANCE_API_KEY and "
                "BINANCE_API_SECRET in your environment or .env file."
            )

        logger.debug("Initializing Binance Client with Testnet configuration...")
        
        try:
            # Initialize python-binance Client
            self.client = Client(
                api_key=self.api_key,
                api_secret=self.api_secret,
                testnet=True
            )
            
            # Explicitly force Futures Testnet URL to guarantee USDT-M Futures Testnet routing
            self.client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"
            logger.info("Successfully initialized Binance Futures Testnet Client.")
            
        except Exception as e:
            logger.exception("Failed to initialize python-binance Client: %s", e)
            raise

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """
        Place a MARKET order on Binance USDT-M Futures Testnet.

        Args:
            symbol: Trading pair symbol (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            quantity: The transaction quantity.

        Returns:
            The raw JSON API response dict from Binance.
        """
        logger.info(
            "Placing MARKET Order: symbol=%s, side=%s, quantity=%s",
            symbol, side, quantity
        )
        
        # Log request arguments
        logger.debug(
            "API Request Detail (futures_create_order): symbol=%s, side=%s, type=MARKET, quantity=%s",
            symbol, side, quantity
        )
        
        response = self.client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity
        )
        
        # Log response
        logger.debug("API Response Detail: %s", response)
        logger.info("MARKET Order placed successfully. OrderID: %s", response.get("orderId"))
        
        return response

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Dict[str, Any]:
        """
        Place a LIMIT order on Binance USDT-M Futures Testnet.
        Uses GTC (Good 'Till Cancelled) as the default time-in-force option.

        Args:
            symbol: Trading pair symbol (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            quantity: The transaction quantity.
            price: The order limit price.

        Returns:
            The raw JSON API response dict from Binance.
        """
        logger.info(
            "Placing LIMIT Order: symbol=%s, side=%s, quantity=%s, price=%s",
            symbol, side, quantity, price
        )
        
        # Log request arguments
        logger.debug(
            "API Request Detail (futures_create_order): symbol=%s, side=%s, type=LIMIT, quantity=%s, price=%s, timeInForce=GTC",
            symbol, side, quantity, price
        )
        
        response = self.client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce="GTC"
        )
        
        # Log response
        logger.debug("API Response Detail: %s", response)
        logger.info("LIMIT Order placed successfully. OrderID: %s", response.get("orderId"))
        
        return response
