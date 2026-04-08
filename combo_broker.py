"""
Upstox + Zerodha combo connector.
Designed for:
- Quotes / market data: Upstox preferred
- Order execution: Zerodha preferred
with fallback across both.
"""

import logging
from typing import Any, Dict, List, Optional

from config import PREFERRED_ORDER_BROKER, PREFERRED_QUOTE_BROKER
from upstox_connector import UpstoxConnector
from zerodha_connector import ZerodhaConnector

logger = logging.getLogger(__name__)


class ComboBrokerConnector:
    def __init__(self) -> None:
        self.upstox = UpstoxConnector()
        self.zerodha = ZerodhaConnector()
        self.is_connected = False

    def connect(self) -> bool:
        """
        Connect both brokers where possible.
        Returns True if at least one broker is connected.
        """
        up_ok = self.upstox.connect()
        ze_ok = self.zerodha.connect()
        self.is_connected = up_ok or ze_ok
        logger.info("Combo broker status | upstox=%s zerodha=%s", up_ok, ze_ok)
        return self.is_connected

    def get_status(self) -> Dict[str, bool]:
        return {
            "upstox": bool(self.upstox.is_connected),
            "zerodha": bool(self.zerodha.is_connected),
            "any": bool(self.upstox.is_connected or self.zerodha.is_connected),
        }

    def get_login_urls(self) -> Dict[str, Optional[str]]:
        return {
            "upstox": self.upstox.get_login_url(),
            "zerodha": self.zerodha.get_login_url(),
        }

    def generate_upstox_session(self, auth_code: str) -> Optional[str]:
        return self.upstox.generate_session(auth_code)

    def generate_zerodha_session(self, request_token: str) -> Optional[str]:
        return self.zerodha.generate_session(request_token)

    def _ordered_quote_sources(self) -> List[str]:
        pref = PREFERRED_QUOTE_BROKER
        return ["upstox", "zerodha"] if pref == "upstox" else ["zerodha", "upstox"]

    def _ordered_order_sources(self) -> List[str]:
        pref = PREFERRED_ORDER_BROKER
        return ["zerodha", "upstox"] if pref == "zerodha" else ["upstox", "zerodha"]

    def get_quote(self, instrument: str) -> Optional[Dict[str, Any]]:
        """
        Get quote from preferred source with fallback.
        """
        if not self.is_connected:
            self.connect()

        for source in self._ordered_quote_sources():
            if source == "upstox":
                quote = self.upstox.get_quote(instrument)
                if quote:
                    return quote
            else:
                quote = self.zerodha.get_quote(instrument)
                if quote:
                    return quote
        return None

    def place_order(
        self,
        symbol: str,
        quantity: int,
        side: str = "BUY",
        price: Optional[float] = None,
        order_type: Optional[str] = None,
        instrument_token: Optional[str] = None,
    ) -> Optional[str]:
        """
        Place order using preferred broker with fallback.
        """
        if not self.is_connected:
            self.connect()

        normalized_side = side.upper()
        normalized_order_type = order_type or ("LIMIT" if price is not None else "MARKET")

        for source in self._ordered_order_sources():
            if source == "zerodha":
                order_id = self.zerodha.place_order(
                    symbol=symbol,
                    quantity=quantity,
                    price=0 if price is None else float(price),
                    order_type=normalized_order_type,
                    side=normalized_side,
                )
                if order_id:
                    return order_id
            else:
                order_id = self.upstox.place_order(
                    symbol=symbol,
                    quantity=quantity,
                    side=normalized_side,
                    price=price,
                    instrument_token=instrument_token,
                )
                if order_id:
                    return order_id
        return None

    def get_positions(self) -> List[Dict[str, Any]]:
        """
        Return positions in a Zerodha-like shape for dashboard compatibility.
        """
        if not self.is_connected:
            self.connect()

        # Prefer Zerodha shape if available.
        ze_positions = self.zerodha.get_positions() if self.zerodha.is_connected else None
        if ze_positions:
            if isinstance(ze_positions, dict) and "net" in ze_positions:
                return ze_positions.get("net", []) or []
            if isinstance(ze_positions, list):
                return ze_positions

        up_positions = self.upstox.get_positions() if self.upstox.is_connected else None
        if not up_positions:
            return []

        normalized: List[Dict[str, Any]] = []
        for row in up_positions:
            tradingsymbol = (
                row.get("trading_symbol")
                or row.get("symbol")
                or row.get("instrument_token")
                or "UNKNOWN"
            )
            quantity = row.get("quantity", row.get("net_quantity", 0))
            avg_price = row.get("average_price", row.get("buy_price", 0))
            last_price = row.get("last_price", row.get("ltp", avg_price))
            normalized.append(
                {
                    "tradingsymbol": tradingsymbol,
                    "quantity": quantity,
                    "average_price": avg_price,
                    "last_price": last_price,
                }
            )
        return normalized

    def get_account_details(self) -> Optional[Dict[str, Any]]:
        if self.zerodha.is_connected:
            profile = self.zerodha.get_account_details()
            if profile:
                return profile
        if self.upstox.is_connected:
            profile = self.upstox.get_account_details()
            if profile:
                return profile
        return None
    
    def fetch_data(self, symbol: str, interval: str = '1d', days: int = 90) -> Optional[Any]:
        """
        Fetch OHLCV data from professional database.
        Real data from NSE via Upstox/yfinance.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE', 'TCS', 'INFY')
            interval: Candle interval ('1d', '1h', '15m')
            days: Number of days of historical data
        
        Returns:
            pandas DataFrame with OHLCV data from database
        """
        try:
            from database_manager import DatabaseManager
            from upstox_data_fetcher import UpstoxDataFetcher
            import time
            
            # Initialize database and fetcher
            db = DatabaseManager()
            fetcher = UpstoxDataFetcher(db)
            
            # First, try to get data from database
            logger.info(f"Fetching {symbol} from database...")
            df = db.get_ohlcv(symbol, days=days, interval=interval)
            
            if df is None or len(df) < 20:
                # Database empty or insufficient data, fetch from Upstox/yfinance
                logger.warning(f"Database has insufficient data for {symbol}, fetching REAL data...")
                df = fetcher.fetch_historical_ohlcv(symbol, period=f'{days}d', interval=interval)
                
                if df is None:
                    logger.error(f"❌ Failed to fetch data for {symbol}")
                    return None
            
            logger.info(f"✅ Retrieved {len(df)} REAL candles for {symbol} from database")
            db.close()
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return None
        
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None


