"""
Upstox REST connector.
Implements auth, quotes, orders, and positions using Upstox HTTP APIs.
"""

import json
import logging
from typing import Any, Dict, Optional

import requests

from config import (
    UPSTOX_ACCESS_TOKEN,
    UPSTOX_API_KEY,
    UPSTOX_API_SECRET,
    UPSTOX_REDIRECT_URI,
    UPSTOX_SYMBOL_MAP_JSON,
)

logger = logging.getLogger(__name__)


class UpstoxConnector:
    AUTH_DIALOG_URL = "https://api-v2.upstox.com/login/authorization/dialog"
    TOKEN_URL = "https://api-v2.upstox.com/login/authorization/token"
    API_BASE = "https://api.upstox.com/v2"
    ORDER_BASE = "https://api-hft.upstox.com/v2"

    def __init__(self) -> None:
        self.api_key = UPSTOX_API_KEY
        self.api_secret = UPSTOX_API_SECRET
        self.redirect_uri = UPSTOX_REDIRECT_URI
        self.access_token = UPSTOX_ACCESS_TOKEN
        self.is_connected = False
        self.session = requests.Session()
        self.symbol_map = self._load_symbol_map(UPSTOX_SYMBOL_MAP_JSON)
        self._refresh_auth_headers()

    def _load_symbol_map(self, raw: str) -> Dict[str, str]:
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return {str(k).upper(): str(v) for k, v in parsed.items()}
        except Exception as e:
            logger.warning("Invalid UPSTOX_SYMBOL_MAP_JSON: %s", e)
        return {}

    def _refresh_auth_headers(self) -> None:
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )
        if self.access_token:
            self.session.headers["Authorization"] = f"Bearer {self.access_token}"
        elif "Authorization" in self.session.headers:
            self.session.headers.pop("Authorization")

    def connect(self) -> bool:
        """
        Validate access token by hitting profile endpoint.
        """
        if not self.access_token:
            logger.warning("Upstox access token missing. Generate via get_login_url().")
            return False
        try:
            profile = self.get_account_details()
            self.is_connected = bool(profile)
            if self.is_connected:
                logger.info("Connected to Upstox")
            return self.is_connected
        except Exception as e:
            logger.error("Upstox connection failed: %s", e)
            self.is_connected = False
            return False

    def get_login_url(self, state: str = "combo_broker") -> Optional[str]:
        if not self.api_key or not self.redirect_uri:
            logger.warning("UPSTOX_API_KEY/UPSTOX_REDIRECT_URI not configured.")
            return None
        return (
            f"{self.AUTH_DIALOG_URL}?response_type=code"
            f"&client_id={self.api_key}"
            f"&redirect_uri={self.redirect_uri}"
            f"&state={state}"
        )

    def generate_session(self, auth_code: str) -> Optional[str]:
        """
        Exchange OAuth code for access token.
        """
        if not (self.api_key and self.api_secret and self.redirect_uri):
            logger.error("Missing Upstox API key/secret/redirect URI in env.")
            return None

        payload = {
            "code": auth_code,
            "client_id": self.api_key,
            "client_secret": self.api_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code",
        }
        headers = {"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"}
        try:
            resp = requests.post(self.TOKEN_URL, data=payload, headers=headers, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            token = data.get("access_token")
            if not token:
                logger.error("Upstox token response missing access_token: %s", data)
                return None
            self.access_token = token
            self._refresh_auth_headers()
            self.is_connected = True
            logger.info("Upstox session generated successfully")
            return token
        except Exception as e:
            logger.error("Upstox session generation failed: %s", e)
            return None

    def _normalize_instrument_key(self, symbol_or_key: str) -> Optional[str]:
        if not symbol_or_key:
            return None
        raw = symbol_or_key.strip()
        if "|" in raw:
            return raw
        # Try optional env mapping first.
        upper_raw = raw.upper()
        mapped = self.symbol_map.get(upper_raw)
        if not mapped and upper_raw.endswith(".NS"):
            mapped = self.symbol_map.get(upper_raw.replace(".NS", ""))
        if not mapped and upper_raw.startswith("NSE:"):
            mapped = self.symbol_map.get(upper_raw.replace("NSE:", ""))
        if mapped:
            return mapped
        return None

    def get_quote(self, symbol_or_key: str) -> Optional[Dict[str, Any]]:
        """
        Get quote from Upstox.
        Requires instrument key (example: NSE_EQ|INE002A01018), or a symbol
        that exists in UPSTOX_SYMBOL_MAP_JSON.
        """
        if not self.is_connected:
            self.connect()
        instrument_key = self._normalize_instrument_key(symbol_or_key)
        if not instrument_key:
            logger.warning(
                "Cannot fetch Upstox quote for '%s'. Provide instrument key or UPSTOX_SYMBOL_MAP_JSON mapping.",
                symbol_or_key,
            )
            return None

        try:
            resp = self.session.get(
                f"{self.API_BASE}/market-quote/quotes",
                params={"instrument_key": instrument_key},
                timeout=15,
            )
            resp.raise_for_status()
            payload = resp.json()
            data = payload.get("data", {}) or {}
            if not data:
                return None

            # Upstox returns a dict keyed by instrument key / symbol-like keys.
            first_key = next(iter(data.keys()))
            row = data[first_key]
            parsed = {
                "last_price": row.get("last_price"),
                "symbol": row.get("symbol"),
                "instrument_token": row.get("instrument_token"),
            }
            result = {symbol_or_key: parsed, first_key: parsed}
            symbol = row.get("symbol")
            if symbol:
                result[symbol] = parsed
            token = row.get("instrument_token")
            if token:
                result[token] = parsed
            return result
        except Exception as e:
            logger.error("Upstox quote fetch failed: %s", e)
            return None

    def place_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        price: Optional[float] = None,
        instrument_token: Optional[str] = None,
        product: str = "I",
    ) -> Optional[str]:
        """
        Place order on Upstox.
        instrument_token is required unless symbol exists in UPSTOX_SYMBOL_MAP_JSON
        or symbol itself is already instrument key format.
        """
        if not self.is_connected:
            self.connect()

        token = instrument_token or self._normalize_instrument_key(symbol)
        if not token:
            logger.error(
                "Upstox order requires instrument token. Pass instrument_token or map symbol in UPSTOX_SYMBOL_MAP_JSON."
            )
            return None

        payload = {
            "quantity": int(quantity),
            "product": product,
            "validity": "DAY",
            "price": float(price) if price is not None else 0,
            "tag": "combo-api",
            "instrument_token": token,
            "order_type": "LIMIT" if price is not None else "MARKET",
            "transaction_type": side.upper(),
            "disclosed_quantity": 0,
            "trigger_price": 0,
            "is_amo": False,
        }
        try:
            resp = self.session.post(f"{self.ORDER_BASE}/order/place", json=payload, timeout=20)
            resp.raise_for_status()
            data = resp.json().get("data", {}) or {}
            order_id = data.get("order_id")
            logger.info("Upstox order placed: %s | token=%s", order_id, token)
            return order_id
        except Exception as e:
            logger.error("Upstox order failed: %s", e)
            return None

    def get_positions(self) -> Optional[Any]:
        try:
            resp = self.session.get(f"{self.API_BASE}/portfolio/short-term-positions", timeout=20)
            resp.raise_for_status()
            return resp.json().get("data", [])
        except Exception as e:
            logger.error("Upstox positions fetch failed: %s", e)
            return None

    def get_account_details(self) -> Optional[Dict[str, Any]]:
        try:
            resp = self.session.get(f"{self.API_BASE}/user/profile", timeout=20)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as e:
            logger.error("Upstox profile fetch failed: %s", e)
            return None
