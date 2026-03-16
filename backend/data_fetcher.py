import math
import yfinance as yf
import pandas as pd
from datetime import datetime
from cachetools import TTLCache


def _safe_float(v):
    """Return None for NaN/Inf, otherwise the value itself."""
    if v is None:
        return None
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v

_info_cache = TTLCache(maxsize=200, ttl=600)
_history_cache = TTLCache(maxsize=200, ttl=300)
_news_cache = TTLCache(maxsize=200, ttl=300)


def get_stock_history(ticker: str, period: str = "1y", interval: str = "1d") -> list[dict]:
    key = f"{ticker}_{period}_{interval}"
    if key in _history_cache:
        return _history_cache[key]

    stock = yf.Ticker(ticker)
    df = stock.history(period=period, interval=interval)
    if df.empty:
        return []
    df.index = df.index.tz_localize(None)
    records = []
    for row in df.itertuples():
        o, h, l, c = row.Open, row.High, row.Low, row.Close
        if any(math.isnan(x) for x in (o, h, l, c)):
            continue
        records.append({
            "time": row.Index.strftime("%Y-%m-%d") if interval not in ("1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h")
            else int(row.Index.timestamp()),
            "open": round(o, 2),
            "high": round(h, 2),
            "low": round(l, 2),
            "close": round(c, 2),
            "volume": int(row.Volume) if not math.isnan(row.Volume) else 0,
        })
    _history_cache[key] = records
    return records


def get_training_data(ticker: str) -> pd.DataFrame:
    stock = yf.Ticker(ticker)
    df = stock.history(period="max", interval="1d")
    if df.empty:
        return pd.DataFrame()
    df.index = df.index.tz_localize(None)
    return df


def get_company_info(ticker: str) -> dict:
    if ticker in _info_cache:
        cached = _info_cache[ticker]
        if cached.get("currentPrice") or cached.get("regularMarketPrice"):
            return cached

    stock = yf.Ticker(ticker)
    info = {}
    try:
        info = stock.info or {}
    except Exception:
        pass

    if not info.get("currentPrice") and not info.get("regularMarketPrice"):
        try:
            fi = stock.fast_info
            price = float(getattr(fi, "last_price", 0) or 0)
            prev = float(getattr(fi, "previous_close", 0) or 0)
            mc = int(getattr(fi, "market_cap", 0) or 0)
            if price > 0:
                info["currentPrice"] = price
                info["regularMarketPrice"] = price
            if prev > 0:
                info["previousClose"] = prev
                info["regularMarketPreviousClose"] = prev
            if mc > 0:
                info["marketCap"] = mc
        except Exception:
            pass

    if info.get("currentPrice") or info.get("regularMarketPrice"):
        _info_cache[ticker] = info
    return info


def get_company_news(ticker: str) -> list[dict]:
    if ticker in _news_cache:
        return _news_cache[ticker]

    stock = yf.Ticker(ticker)
    parsed = []
    try:
        raw = stock.news or []
    except Exception:
        raw = []

    for item in raw:
        entry = {}
        if "content" in item and isinstance(item["content"], dict):
            c = item["content"]
            entry["title"] = c.get("title", "")
            entry["publisher"] = c.get("provider", {}).get("displayName", "Unknown")
            entry["link"] = c.get("canonicalUrl", {}).get("url", "#")
            entry["published"] = c.get("pubDate", "")
            entry["summary"] = c.get("summary", "") if isinstance(c.get("summary"), str) else ""
            thumb = c.get("thumbnail")
            if thumb and isinstance(thumb, dict):
                res = thumb.get("resolutions", [])
                entry["thumbnail"] = res[-1].get("url", "") if res else ""
            else:
                entry["thumbnail"] = ""
        else:
            entry["title"] = item.get("title", "")
            entry["publisher"] = item.get("publisher", "Unknown")
            entry["link"] = item.get("link", "#")
            ts = item.get("providerPublishTime")
            entry["published"] = datetime.fromtimestamp(ts).isoformat() if ts else ""
            entry["summary"] = ""
            entry["thumbnail"] = ""

        if entry.get("title"):
            parsed.append(entry)

    _news_cache[ticker] = parsed
    return parsed


def validate_ticker(ticker: str) -> dict | None:
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        name = info.get("longName") or info.get("shortName")
        if not name:
            return None
        return {
            "ticker": ticker,
            "name": name,
            "exchange": info.get("exchange", ""),
            "type": info.get("quoteType", ""),
        }
    except Exception:
        return None


def get_key_metrics(info: dict) -> dict:
    fields = {
        "marketCap": "Market Cap",
        "trailingPE": "P/E Ratio",
        "forwardPE": "Forward P/E",
        "fiftyTwoWeekHigh": "52-Wk High",
        "fiftyTwoWeekLow": "52-Wk Low",
        "averageVolume": "Avg Volume",
        "dividendYield": "Dividend Yield",
        "beta": "Beta",
        "trailingEps": "EPS (TTM)",
        "totalRevenue": "Revenue",
        "profitMargins": "Profit Margin",
    }
    metrics = {}
    for key, label in fields.items():
        v = _safe_float(info.get(key))
        if v is not None:
            metrics[label] = v
    return metrics


def get_financial_data(info: dict) -> dict:
    def _pick(keys):
        out = {}
        for label, key in keys:
            v = _safe_float(info.get(key))
            if v is not None:
                out[label] = v
        return out

    return {
        "valuation": _pick([
            ("Market Cap", "marketCap"), ("Enterprise Value", "enterpriseValue"),
            ("P/E (Trailing)", "trailingPE"), ("P/E (Forward)", "forwardPE"),
            ("PEG Ratio", "pegRatio"), ("Price/Book", "priceToBook"),
        ]),
        "profitability": _pick([
            ("Profit Margin", "profitMargins"), ("Operating Margin", "operatingMargins"),
            ("ROE", "returnOnEquity"), ("ROA", "returnOnAssets"),
            ("Revenue", "totalRevenue"), ("Net Income", "netIncomeToCommon"),
        ]),
        "dividends": _pick([
            ("Dividend Rate", "dividendRate"), ("Dividend Yield", "dividendYield"),
            ("Payout Ratio", "payoutRatio"), ("Beta", "beta"),
            ("52-Wk High", "fiftyTwoWeekHigh"), ("52-Wk Low", "fiftyTwoWeekLow"),
        ]),
    }
