"""
ZERODHA REAL-TIME CONNECTOR
Manages WebSocket connection to Zerodha for live price updates
"""

from kiteconnect import KiteConnect, KiteTicker
from config import ZERODHA_API_KEY, ZERODHA_USERID
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class ZerodhaRealTimeConnector:
    def __init__(self):
        self.api_key = ZERODHA_API_KEY
        self.access_token = os.getenv("ZERODHA_ACCESS_TOKEN", "")
        self.kite = None
        self.ticker = None
        self.is_connected = False
        self.live_prices = {}
        
    def connect(self):
        """Connect to Zerodha WebSocket"""
        try:
            if not self.access_token or self.access_token == "your_access_token_here":
                logger.warning("⚠️ Zerodha access token not configured")
                return False
            
            self.kite = KiteConnect(api_key=self.api_key)
            self.kite.set_access_token(self.access_token)
            
            # Initialize ticker
            self.ticker = KiteTicker(self.api_key, self.access_token)
            
            # Callbacks
            self.ticker.on_connect = self.on_connect
            self.ticker.on_ticks = self.on_ticks
            self.ticker.on_error = self.on_error
            self.ticker.on_close = self.on_close
            
            # Start connection
            self.ticker.connect(threaded=True)
            self.is_connected = True
            logger.info("✅ Connected to Zerodha WebSocket")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Zerodha connection failed: {e}")
            return False
    
    def subscribe_stocks(self, stock_tokens):
        """Subscribe to stock price updates"""
        try:
            if self.ticker:
                self.ticker.subscribe(stock_tokens)
                logger.info(f"✅ Subscribed to {len(stock_tokens)} stocks")
        except Exception as e:
            logger.error(f"Subscription failed: {e}")
    
    def on_connect(self):
        """Called when connected"""
        logger.info("🔗 Zerodha WebSocket connected")
        # Subscribe to initial stocks
        nifty_50_tokens = [3, 4, 5, 7, 13, 18, 20, 23, 27, 29]  # Example tokens
        self.subscribe_stocks(nifty_50_tokens)
    
    def on_ticks(self, ws, ticks):
        """Called when prices update"""
        for tick in ticks:
            instrument_token = tick.get('instrument_token')
            price = tick.get('last_price')
            self.live_prices[instrument_token] = price
    
    def on_error(self, ws, error):
        """Called on error"""
        logger.error(f"❌ WebSocket error: {error}")
    
    def on_close(self, ws):
        """Called when connection closes"""
        logger.warning("⚠️ WebSocket connection closed")
        self.is_connected = False
    
    def get_live_price(self, token):
        """Get current live price"""
        return self.live_prices.get(token, 0)
    
    def place_order(self, symbol, quantity, side, price=None):
        """Place an order - LIMIT if price specified, MARKET if not"""
        try:
            if not self.kite:
                logger.error("Kite not initialized")
                return None
            
            # Use LIMIT order if price specified, otherwise MARKET order
            order_type = KiteConnect.ORDER_TYPE_LIMIT if price else KiteConnect.ORDER_TYPE_MARKET
            
            orderid = self.kite.place_order(
                variety=KiteConnect.VARIETY_REGULAR,
                exchange=KiteConnect.EXCHANGE_NSE,
                tradingsymbol=symbol,
                transaction_type=side,  # BUY or SELL
                quantity=quantity,
                price=price if price else 0,
                order_type=order_type,
                product=KiteConnect.PRODUCT_INTRADAY
            )
            logger.info(f"✅ Order placed: {orderid} | Type: 'LIMIT@₹{price}' if price else 'MARKET'")
            return orderid
            
        except Exception as e:
            logger.error(f"❌ Order placement failed: {e}")
            return None
    
    def get_positions(self):
        """Get current positions"""
        try:
            if not self.kite:
                return []
            positions = self.kite.positions()
            return positions.get('net', [])
        except Exception as e:
            logger.error(f"Failed to fetch positions: {e}")
            return []
    
    def close_connection(self):
        """Close WebSocket connection"""
        try:
            if self.ticker:
                self.ticker.close()
            logger.info("WebSocket connection closed")
        except Exception as e:
            logger.error(f"Error closing connection: {e}")
