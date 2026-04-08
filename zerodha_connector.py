"""
Zerodha KiteConnect integration.
Handles auth, quotes, orders, and positions.
"""

import logging
from typing import Any, Dict, Optional

try:
    from kiteconnect import KiteConnect
    KITE_AVAILABLE = True
except ImportError:
    KITE_AVAILABLE = False
    KiteConnect = None  # type: ignore[assignment]

from config import ZERODHA_API_KEY, ZERODHA_ACCESS_TOKEN, ZERODHA_USERID, ZERODHA_PASSWORD

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ZerodhaConnector:
    def __init__(self) -> None:
        self.api_key = ZERODHA_API_KEY
        self.access_token = ZERODHA_ACCESS_TOKEN
        self.kite: Optional[KiteConnect] = None
        self.is_connected = False

    def connect(self) -> bool:
        """Connect to Zerodha KiteConnect with existing access token."""
        try:
            if not KITE_AVAILABLE:
                logger.warning("KiteConnect not available. Trading disabled.")
                return False

            if not self.api_key or self.api_key in {"your_api_key", "your_api_key_here"}:
                logger.warning("Zerodha API key not configured.")
                return False

            self.kite = KiteConnect(api_key=self.api_key)

            if self.access_token:
                self.kite.set_access_token(self.access_token)
                self.is_connected = True
                logger.info("Connected to Zerodha using access token")
            else:
                logger.warning("No Zerodha access token found. Use generate_session().")

            return self.is_connected
        except Exception as e:
            logger.error("Zerodha connection failed: %s", e)
            return False

    def generate_session(self, request_token: str) -> Optional[str]:
        """
        Generate access token from request token.
        Note: Zerodha requires API secret. This project reads it from ZERODHA_PASSWORD
        to avoid introducing another env key in existing setups.
        """
        try:
            if not KITE_AVAILABLE:
                logger.error("KiteConnect library is not installed.")
                return None

            if not self.kite:
                self.kite = KiteConnect(api_key=self.api_key)

            api_secret = ZERODHA_PASSWORD
            if not api_secret:
                logger.error("ZERODHA_PASSWORD is empty (used as API secret here).")
                return None

            session = self.kite.generate_session(request_token, api_secret=api_secret)
            access_token = session.get("access_token")
            if not access_token:
                logger.error("No access token returned from Zerodha session API.")
                return None

            self.access_token = access_token
            self.kite.set_access_token(access_token)
            self.is_connected = True
            logger.info("Zerodha session generated for user: %s", session.get("user_name", ZERODHA_USERID))
            return access_token
        except Exception as e:
            logger.error("Session generation failed: %s", e)
            return None

    def get_login_url(self) -> Optional[str]:
        """Get Zerodha login URL for request_token generation."""
        try:
            if not KITE_AVAILABLE:
                return None
            if not self.kite:
                self.kite = KiteConnect(api_key=self.api_key)
            return self.kite.login_url()
        except Exception as e:
            logger.error("Failed to get login URL: %s", e)
            return None

    def get_quote(self, instruments: Any) -> Optional[Dict[str, Any]]:
        """Get real-time quote for instrument(s)."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None
            return self.kite.quote(instruments)
        except Exception as e:
            logger.error("Quote fetch failed: %s", e)
            return None

    def place_order(
        self,
        symbol: str,
        quantity: int,
        price: float,
        order_type: str = "MARKET",
        side: str = "BUY",
    ) -> Optional[str]:
        """Place an order on Zerodha."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None

            order_id = self.kite.place_order(
                variety="regular",
                exchange="NSE",
                tradingsymbol=symbol,
                transaction_type=side,
                quantity=quantity,
                price=price if order_type == "LIMIT" else 0,
                order_type=order_type,
                product="MIS",
            )
            logger.info("Order placed: %s | qty=%s | type=%s", symbol, quantity, order_type)
            return order_id
        except Exception as e:
            logger.error("Order failed: %s", e)
            return None

    def place_bracket_order(
        self,
        symbol: str,
        quantity: int,
        price: float,
        stoploss_price: float,
        target_price: float,
    ) -> Optional[str]:
        """Place bracket order (if available in account/product settings)."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None

            order_id = self.kite.place_order(
                variety="bo",
                exchange="NSE",
                tradingsymbol=symbol,
                transaction_type="BUY",
                quantity=quantity,
                price=price,
                order_type="LIMIT",
                product="MIS",
                squareoff=target_price - price,
                stoploss=price - stoploss_price,
            )
            logger.info("Bracket order placed: %s", symbol)
            return order_id
        except Exception as e:
            logger.error("Bracket order failed: %s", e)
            return None

    def get_positions(self) -> Optional[Dict[str, Any]]:
        """Get current positions."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None
            return self.kite.positions()
        except Exception as e:
            logger.error("Position fetch failed: %s", e)
            return None

    def get_orders(self) -> Optional[Any]:
        """Get all orders for today."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None
            return self.kite.orders()
        except Exception as e:
            logger.error("Order fetch failed: %s", e)
            return None

    def cancel_order(self, order_id: str) -> Optional[Any]:
        """Cancel an order."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None
            response = self.kite.cancel_order(variety="regular", order_id=order_id)
            logger.info("Order cancelled: %s", order_id)
            return response
        except Exception as e:
            logger.error("Cancel failed: %s", e)
            return None

    def get_instruments(self, exchange: str = "NSE") -> Optional[Any]:
        """Get available instruments for exchange."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None
            return self.kite.instruments(exchange)
        except Exception as e:
            logger.error("Instruments fetch failed: %s", e)
            return None

    def get_account_details(self) -> Optional[Dict[str, Any]]:
        """Get account profile."""
        try:
            if not self.is_connected:
                self.connect()
            if not self.kite:
                return None
            return self.kite.profile()
        except Exception as e:
            logger.error("Profile fetch failed: %s", e)
            return None


zerodha = ZerodhaConnector()


if __name__ == "__main__":
    zerodha.connect()
    print(f"Connected: {zerodha.is_connected}")
