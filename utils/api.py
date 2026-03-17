import requests
import pandas as pd
from datetime import datetime, timedelta


class PolygonClient:
    BASE_URL = "https://api.massive.com"

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.params = {"apiKey": api_key}

    def _get(self, path: str, params: dict = None):
        try:
            resp = self.session.get(f"{self.BASE_URL}{path}", params=params, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception:
            return None

    def get_snapshot(self, ticker: str):
        data = self._get(f"/v2/snapshot/locale/us/markets/stocks/tickers/{ticker}")
        if data and data.get("status") == "OK":
            return data.get("ticker")
        return None

    def get_ticker_details(self, ticker: str):
        data = self._get(f"/v3/reference/tickers/{ticker}")
        if data and data.get("status") == "OK":
            return data.get("results")
        return None

    def get_prev_close(self, ticker: str):
        data = self._get(f"/v2/aggs/ticker/{ticker}/prev")
        if data and data.get("resultsCount", 0) > 0:
            return data["results"][0]
        return None

    def get_aggregates(self, ticker: str, timeframe: str) -> pd.DataFrame | None:
        delta_map = {
            "1W": timedelta(weeks=1),
            "1M": timedelta(days=30),
            "3M": timedelta(days=90),
            "6M": timedelta(days=180),
            "1Y": timedelta(days=365),
            "2Y": timedelta(days=730),
        }
        delta = delta_map.get(timeframe, timedelta(days=90))
        end = datetime.today()
        start = end - delta

        multiplier = 1
        span = "day"
        if timeframe == "1W":
            multiplier, span = 1, "hour"

        data = self._get(
            f"/v2/aggs/ticker/{ticker}/range/{multiplier}/{span}"
            f"/{start.strftime('%Y-%m-%d')}/{end.strftime('%Y-%m-%d')}",
            params={"adjusted": "true", "sort": "asc", "limit": 5000},
        )
        if not data or data.get("resultsCount", 0) == 0:
            return None

        df = pd.DataFrame(data["results"])
        df["date"] = pd.to_datetime(df["t"], unit="ms")
        df = df.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "vw": "vwap"})
        return df[["date", "open", "high", "low", "close", "volume", "vwap"]]
