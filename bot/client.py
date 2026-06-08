import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

logger = setup_logger("client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceClient:
    """Thin wrapper around Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                    #
    # ------------------------------------------------------------------ #

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, params: Dict[str, Any]) -> str:
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _signed_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if params is None:
            params = {}

        params["timestamp"] = self._timestamp()
        params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"

        logger.debug("REQUEST  %s %s | params: %s", method.upper(), url, params)

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=10)
            else:
                response = self.session.post(url, data=params, timeout=10)
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error while calling %s: %s", url, exc)
            raise ConnectionError(f"Network error: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise TimeoutError(f"Request timed out: {exc}") from exc

        logger.debug("RESPONSE %s | status: %s | body: %s", url, response.status_code, response.text)

        try:
            data = response.json()
        except ValueError:
            logger.error("Non-JSON response from API: %s", response.text)
            raise BinanceAPIError(-1, f"Non-JSON response: {response.text}")

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            logger.error("API error | code=%s msg=%s", data.get("code"), data.get("msg"))
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        return data

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch futures account info (balance, positions)."""
        return self._signed_request("GET", "/fapi/v2/account")

    def new_order(self, **kwargs) -> Dict[str, Any]:
        """Place a new futures order. Kwargs map 1-to-1 to Binance API params."""
        return self._signed_request("POST", "/fapi/v1/order", params=kwargs)
