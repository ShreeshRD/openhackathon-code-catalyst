"""Stock price fetcher using yfinance (no API key required)."""

from datetime import datetime, timezone

import yfinance as yf

SOURCE_NAME = "yfinance"


def fetch_stock_price(ticker: str) -> dict:
    """Fetch the latest price for a ticker.

    Returns:
        {"ticker", "price", "fetched_at", "source_name", "is_mock"}

    On any failure, returns the same shape with is_mock=True and price=None
    rather than fabricating a plausible-looking price.
    """
    fetched_at = datetime.now(timezone.utc).isoformat()
    try:
        info = yf.Ticker(ticker)
        price = None
        try:
            price = info.fast_info.last_price
        except Exception:
            pass
        if price is None:
            hist = info.history(period="1d")
            if not hist.empty and "Close" in hist.columns:
                price = float(hist["Close"].iloc[-1])
        if price is None:
            return {
                "ticker": ticker,
                "price": None,
                "fetched_at": fetched_at,
                "source_name": SOURCE_NAME,
                "is_mock": True,
            }
        return {
            "ticker": ticker,
            "price": float(price),
            "fetched_at": fetched_at,
            "source_name": SOURCE_NAME,
            "is_mock": False,
        }
    except Exception as exc:
        print(f"[stock_fetcher] Failed to fetch {ticker}: {exc}")
        return {
            "ticker": ticker,
            "price": None,
            "fetched_at": fetched_at,
            "source_name": SOURCE_NAME,
            "is_mock": True,
        }
