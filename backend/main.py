import math
import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from data_fetcher import (
    get_stock_history,
    get_training_data,
    get_company_info,
    get_company_news,
    get_key_metrics,
    get_financial_data,
    validate_ticker,
    _safe_float,
)
from predictor import run_prediction, HORIZON_DAYS, backtest_prediction, BACKTEST_WINDOWS
from screener import scan_top_performers, scan_top_etfs, get_market_banner, get_recommendations, get_allocation, search_suggestions, get_crypto_top_movers, crypto_search_suggestions

app = FastAPI(title="StockVision API")
_pool = ThreadPoolExecutor(max_workers=4)


def _sanitize(obj):
    """Recursively replace NaN/Inf floats with None so JSON serialization never fails."""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _run_in_thread(fn, *args):
    return asyncio.get_event_loop().run_in_executor(_pool, fn, *args)


@app.get("/api/stock/{ticker}")
async def stock_data(
    ticker: str,
    period: str = Query("1y"),
    interval: str = Query("1d"),
):
    ticker = ticker.upper()

    def _fetch():
        history = get_stock_history(ticker, period=period, interval=interval)
        info = get_company_info(ticker)
        news = get_company_news(ticker)
        metrics = get_key_metrics(info)
        financials = get_financial_data(info)
        current_price = _safe_float(info.get("currentPrice")) or _safe_float(info.get("regularMarketPrice"))
        previous_close = _safe_float(info.get("previousClose")) or _safe_float(info.get("regularMarketPreviousClose"))

        if not current_price and history:
            current_price = history[-1]["close"]
        if not previous_close and len(history) >= 2:
            previous_close = history[-2]["close"]

        change = (current_price - previous_close) if current_price and previous_close else 0
        change_pct = (change / previous_close * 100) if previous_close else 0
        return {
            "ticker": ticker,
            "name": info.get("longName") or info.get("shortName") or ticker,
            "price": current_price,
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "previous_close": previous_close,
            "history": history,
            "metrics": metrics,
            "financials": financials,
            "news": news,
            "company": {
                "sector": info.get("sector", ""),
                "industry": info.get("industry", ""),
                "exchange": info.get("exchange", ""),
                "country": info.get("country", ""),
                "website": info.get("website", ""),
                "employees": info.get("fullTimeEmployees"),
                "description": info.get("longBusinessSummary", ""),
                "officers": [
                    {"name": o.get("name", ""), "title": o.get("title", "")}
                    for o in info.get("companyOfficers", [])[:6]
                ],
            },
        }

    return _sanitize(await _run_in_thread(_fetch))


@app.get("/api/predict/{ticker}")
async def predict(
    ticker: str,
    horizon: str = Query("1yr"),
):
    ticker = ticker.upper()
    if horizon not in HORIZON_DAYS:
        raise HTTPException(400, f"Invalid horizon. Use: {list(HORIZON_DAYS.keys())}")

    def _fetch():
        training = get_training_data(ticker)
        if training.empty:
            return None
        return run_prediction(training, horizon=horizon, ticker=ticker)

    result = await _run_in_thread(_fetch)
    if result is None:
        raise HTTPException(422, "Not enough data for prediction")
    return _sanitize(result)


@app.get("/api/top-performers")
async def top_performers():
    return _sanitize(await _run_in_thread(scan_top_performers))


@app.get("/api/market-banner")
async def market_banner():
    return _sanitize(await _run_in_thread(get_market_banner))


@app.get("/api/recommendations")
async def recommendations(account: str = Query("individual")):
    return _sanitize(await _run_in_thread(get_recommendations, account))


@app.get("/api/top-etfs")
async def top_etfs():
    return _sanitize(await _run_in_thread(scan_top_etfs))


@app.get("/api/allocate")
async def allocate(
    amount: float = Query(..., gt=0),
    account: str = Query("individual"),
    positions: int = Query(0, ge=0, le=15),
):
    return _sanitize(await _run_in_thread(get_allocation, amount, account, positions))


@app.get("/api/suggest")
async def suggest(q: str = Query(..., min_length=1)):
    return search_suggestions(q)


@app.get("/api/backtest/{ticker}")
async def backtest(
    ticker: str,
    window: str = Query("3mo"),
):
    ticker = ticker.upper()
    if window not in BACKTEST_WINDOWS:
        raise HTTPException(400, f"Invalid window. Use: {list(BACKTEST_WINDOWS.keys())}")

    def _fetch():
        training = get_training_data(ticker)
        if training.empty:
            return None
        return backtest_prediction(training, window=window, ticker=ticker)

    result = await _run_in_thread(_fetch)
    if result is None:
        raise HTTPException(422, "Not enough data for backtesting")
    return _sanitize(result)


@app.get("/api/crypto-markets")
async def crypto_markets():
    return _sanitize(await _run_in_thread(get_crypto_top_movers))


@app.get("/api/crypto-suggest")
async def crypto_suggest(q: str = Query(..., min_length=1)):
    return crypto_search_suggestions(q)


@app.get("/api/search")
async def search(q: str = Query(..., min_length=1)):
    ticker = q.strip().upper()
    result = await _run_in_thread(validate_ticker, ticker)
    if result is None:
        raise HTTPException(404, f"Ticker '{ticker}' not found")
    return result
