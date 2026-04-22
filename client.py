import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binance.vision"


class BinanceAPIError(Exception):
    """Raised when Binance API returns an error response."""
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")


class BinanceClient:
    """Thin wrapper around Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceClient initialized (Testnet)")

    def _sign(self, params: dict) -> dict:
        """Append HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000) - 1000
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _post(self, endpoint: str, params: dict) -> dict:
        params = self._sign(params)
        url = f"{BASE_URL}{endpoint}"
        logger.debug(f"POST {url} | params={self._safe_params(params)}")
        try:
            response = self.session.post(url, data=params, timeout=10)
            data = response.json()
        except requests.exceptions.ConnectionError:
            logger.error("Network error: Could not connect to Binance Testnet.")
            raise ConnectionError("Network error: Could not connect to Binance Testnet. Check internet connection.")
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise TimeoutError("Request timed out. Please try again.")
        except Exception as e:
            logger.error(f"Unexpected error during request: {e}")
            raise

        logger.debug(f"Response [{response.status_code}]: {data}")

        if isinstance(data, dict) and "code" in data and data["code"] < 0:
            logger.error(f"API error: code={data['code']} msg={data.get('msg')}")
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    def _get(self, endpoint: str, params: dict = None) -> dict:
        params = params or {}
        params = self._sign(params)
        url = f"{BASE_URL}{endpoint}"
        logger.debug(f"GET {url} | params={self._safe_params(params)}")
        try:
            response = self.session.get(url, params=params, timeout=10)
            data = response.json()
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Network error: Could not connect to Binance Testnet.")
        except requests.exceptions.Timeout:
            raise TimeoutError("Request timed out.")

        logger.debug(f"Response [{response.status_code}]: {data}")

        if isinstance(data, dict) and "code" in data and data["code"] < 0:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    def place_order(self, **kwargs) -> dict:
        """Place a futures order. kwargs are passed directly as API params."""
        logger.info(f"Placing order: {kwargs}")
        return self._post("/api/v3/order", kwargs)

    def get_account_info(self) -> dict:
        """Fetch account balance/info."""
        return self._get("/api/v3/account")

    @staticmethod
    def _safe_params(params: dict) -> dict:
        """Mask signature for safe logging."""
        safe = dict(params)
        if "signature" in safe:
            safe["signature"] = "***"
        return safe
