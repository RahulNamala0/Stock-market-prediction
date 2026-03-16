import json
import yfinance as yf
import pandas as pd
import logging
import urllib.request
import threading
from cachetools import TTLCache
from predictor import quick_scan_stock

log = logging.getLogger(__name__)

_sp500_cache = TTLCache(maxsize=1, ttl=86400)
_performers_cache = TTLCache(maxsize=1, ttl=600)
_banner_cache = TTLCache(maxsize=1, ttl=300)
_recommendations_cache = TTLCache(maxsize=1, ttl=1800)
_crypto_cache = TTLCache(maxsize=1, ttl=1800)

INDICES = {
    "^GSPC": "S&P 500",
    "^IXIC": "NASDAQ",
    "^DJI": "DOW 30",
    "^RUT": "Russell 2000",
    "^VIX": "VIX",
    "GC=F": "Gold",
    "CL=F": "Crude Oil",
    "BTC-USD": "Bitcoin",
}


_SEED_ETFS = ["VOO", "SPY", "QQQ", "VTI", "IVV", "AGG", "BND", "GLD", "SCHD", "DIA"]

_etf_ticker_cache = TTLCache(maxsize=1, ttl=86400)
_etf_name_cache = TTLCache(maxsize=500, ttl=86400)


def _fetch_etf_tickers() -> list[str]:
    """Dynamically discover ETF tickers using yfinance Lookup."""
    cache_key = "etfs"
    if cache_key in _etf_ticker_cache:
        return _etf_ticker_cache[cache_key]

    tickers: dict[str, str] = {}

    search_terms = [
        "ETF", "index fund", "vanguard", "ishares", "SPDR", "schwab",
        "invesco", "bond ETF", "dividend ETF", "growth ETF",
        "sector ETF", "technology ETF", "energy ETF", "healthcare ETF",
        "emerging markets", "gold ETF", "real estate ETF", "ARK",
        "total stock market", "S&P 500", "nasdaq ETF", "small cap ETF",
        "international ETF", "commodity ETF", "income ETF", "value ETF",
    ]

    for term in search_terms:
        try:
            lk = yf.Lookup(term)
            df = lk.etf
            if df is not None and not df.empty:
                for sym, row in df.iterrows():
                    sym_str = str(sym).strip().upper()
                    if 2 <= len(sym_str) <= 5 and sym_str.isalpha():
                        name = row.get("shortName") or row.get("longName") or sym_str
                        if isinstance(name, str):
                            tickers[sym_str] = name
                            _etf_name_cache[sym_str] = name
        except Exception:
            continue

    for seed in _SEED_ETFS:
        if seed not in tickers:
            tickers[seed] = seed

    result = sorted(tickers.keys())
    if result:
        _etf_ticker_cache[cache_key] = result
        log.info("Dynamically discovered %d ETFs", len(result))
    return result


def get_etf_tickers() -> list[str]:
    """Public accessor for the dynamic ETF list."""
    return _fetch_etf_tickers()


def _resolve_name(ticker: str) -> str:
    """Resolve a ticker's full name via yfinance, with caching."""
    if ticker in _etf_name_cache:
        return _etf_name_cache[ticker]
    try:
        info = yf.Ticker(ticker).info
        name = info.get("longName") or info.get("shortName") or ticker
        _etf_name_cache[ticker] = name
        return name
    except Exception:
        _etf_name_cache[ticker] = ticker
        return ticker


_etf_discovery_ready = threading.Event()


def _background_etf_discovery():
    """Background task to discover ETFs on startup."""
    tickers = _fetch_etf_tickers()
    _etf_discovery_ready.set()
    log.info("Background ETF discovery complete: %d ETFs", len(tickers))


threading.Thread(target=_background_etf_discovery, daemon=True).start()


def _fetch_sp500() -> dict[str, str]:
    """Fetch current S&P 500 constituents from Wikipedia. Returns {ticker: name}."""
    cache_key = "sp500"
    if cache_key in _sp500_cache:
        return _sp500_cache[cache_key]

    tickers: dict[str, str] = {}
    try:
        url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (StockVision/1.0)"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8")
        tables = pd.read_html(html, match="Symbol")
        df = tables[0]
        for _, row in df.iterrows():
            sym = str(row.get("Symbol", "")).strip().replace(".", "-")
            name = str(row.get("Security", sym)).strip()
            if sym:
                tickers[sym] = name
        log.info("Fetched %d S&P 500 tickers from Wikipedia", len(tickers))
    except Exception as e:
        log.warning("Wikipedia fetch failed: %s", e)

    if not tickers:
        return {}

    _sp500_cache[cache_key] = tickers
    return tickers


def get_sp500_tickers() -> list[str]:
    return list(_fetch_sp500().keys())


def get_ticker_name(ticker: str) -> str:
    sp = _fetch_sp500()
    if ticker in sp:
        return sp[ticker]
    if ticker in _etf_name_cache:
        return _etf_name_cache[ticker]
    return _resolve_name(ticker)


def search_suggestions(query: str, limit: int = 8) -> list[dict]:
    """Return tickers+names matching the query. Searches S&P 500 stocks + ETFs + cryptos."""
    q = query.upper().strip()
    if not q:
        return []

    sp = _fetch_sp500()
    all_tickers = list(sp.keys()) + get_etf_tickers()

    exact = []
    prefix = []
    name_start = []
    name_contains = []
    seen: set[str] = set()

    for tk in all_tickers:
        if tk in seen:
            continue
        if tk == q:
            exact.append(tk)
            seen.add(tk)
        elif tk.startswith(q):
            prefix.append(tk)
            seen.add(tk)

    name_universe: dict[str, str] = dict(sp)
    for tk in get_etf_tickers():
        if tk not in name_universe and tk in _etf_name_cache:
            name_universe[tk] = _etf_name_cache[tk]

    for tk, name in name_universe.items():
        if tk in seen:
            continue
        if name.upper().startswith(q):
            name_start.append(tk)
            seen.add(tk)
        elif q in name.upper():
            name_contains.append(tk)
            seen.add(tk)

    ranked = exact + prefix + name_start + name_contains
    results = []
    for tk in ranked[:limit]:
        name = name_universe.get(tk) or _resolve_name(tk)
        results.append({"ticker": tk, "name": name})

    # Append crypto matches (up to remaining slots)
    remaining = limit - len(results)
    if remaining > 0:
        crypto_hits = crypto_search_suggestions(q, limit=remaining)
        existing_tickers = {r["ticker"] for r in results}
        for ch in crypto_hits:
            if ch["ticker"] not in existing_tickers:
                results.append({"ticker": ch["ticker"], "name": f"{ch['name']} (Crypto)"})
                if len(results) >= limit:
                    break

    return results


def _safe_download(tickers: list[str], period: str = "5d", interval: str = "1d") -> dict[str, pd.DataFrame]:
    """Download price data for a list of tickers. Returns {ticker: DataFrame}."""
    result: dict[str, pd.DataFrame] = {}
    if not tickers:
        return result

    try:
        raw = yf.download(
            tickers, period=period, interval=interval,
            group_by="ticker", progress=False, threads=True,
        )
        if raw is None or raw.empty:
            return result

        if len(tickers) == 1:
            df = raw.dropna(subset=["Close"])
            if len(df) >= 2:
                result[tickers[0]] = df
        else:
            level0 = raw.columns.get_level_values(0).unique()
            for tk in tickers:
                try:
                    if tk not in level0:
                        continue
                    df = raw[tk].dropna(subset=["Close"])
                    if len(df) >= 2:
                        result[tk] = df
                except Exception:
                    continue
    except Exception as e:
        log.warning("Download failed: %s", e)

    return result


# ── Top Performers ───────────────────────────────────────────────────────────

_etf_performers_cache = TTLCache(maxsize=1, ttl=600)


def scan_top_performers() -> dict:
    cache_key = "top"
    if cache_key in _performers_cache:
        return _performers_cache[cache_key]

    all_tickers = get_sp500_tickers()

    if not all_tickers:
        return {"top_gainers": [], "top_market_cap": [], "top_losers": [], "total_scanned": 0}

    etf_tickers = get_etf_tickers()
    scan_pool = list(dict.fromkeys(all_tickers[:200] + etf_tickers[:80]))
    stock_data = _safe_download(scan_pool, period="5d", interval="1d")

    etf_set = set(etf_tickers)
    results = []
    for ticker, df in stock_data.items():
        try:
            current = float(df["Close"].iloc[-1])
            prev = float(df["Close"].iloc[-2])
            day_change = ((current - prev) / prev) * 100
            week_start = float(df["Close"].iloc[0])
            week_change = ((current - week_start) / week_start) * 100
            results.append({
                "ticker": ticker,
                "name": get_ticker_name(ticker),
                "price": round(current, 2),
                "day_change": round(day_change, 2),
                "week_change": round(week_change, 2),
                "is_etf": ticker in etf_set,
            })
        except Exception:
            continue

    if not results:
        return {"top_gainers": [], "top_market_cap": [], "top_losers": [], "total_scanned": 0}

    top_gainers = sorted(results, key=lambda x: x["day_change"], reverse=True)[:15]
    top_losers = sorted(results, key=lambda x: x["day_change"])[:15]

    price_sorted = sorted(results, key=lambda x: x["price"], reverse=True)[:20]
    for stock in price_sorted:
        try:
            mc = getattr(yf.Ticker(stock["ticker"]).fast_info, "market_cap", 0) or 0
            stock["market_cap"] = mc
        except Exception:
            stock["market_cap"] = 0
    top_market_cap = sorted(price_sorted, key=lambda x: x.get("market_cap", 0), reverse=True)[:15]

    output = {
        "top_gainers": top_gainers,
        "top_market_cap": top_market_cap,
        "top_losers": top_losers,
        "total_scanned": len(results),
    }
    _performers_cache[cache_key] = output
    return output


def scan_top_etfs() -> list[dict]:
    """Scan ETFs and return sorted by daily performance."""
    cache_key = "etfs"
    if cache_key in _etf_performers_cache:
        return _etf_performers_cache[cache_key]

    etf_tickers = get_etf_tickers()
    stock_data = _safe_download(etf_tickers[:100], period="5d", interval="1d")
    results = []
    for ticker, df in stock_data.items():
        try:
            current = float(df["Close"].iloc[-1])
            prev = float(df["Close"].iloc[-2])
            day_change = ((current - prev) / prev) * 100
            week_start = float(df["Close"].iloc[0])
            week_change = ((current - week_start) / week_start) * 100
            results.append({
                "ticker": ticker,
                "name": get_ticker_name(ticker),
                "price": round(current, 2),
                "day_change": round(day_change, 2),
                "week_change": round(week_change, 2),
                "is_etf": True,
            })
        except Exception:
            continue

    results.sort(key=lambda x: x["day_change"], reverse=True)
    if results:
        _etf_performers_cache[cache_key] = results
    return results


# ── AI Recommendations ───────────────────────────────────────────────────────

_all_scans_cache = TTLCache(maxsize=1, ttl=1800)

ACCOUNT_PROFILES = {
    "individual": {
        "label": "Individual (Taxable)",
        "description": "General brokerage account — focus on tax-efficient growth and capital gains.",
        "prefer_etfs": ["VOO", "VTI", "QQQ", "SCHD", "VIG", "DGRO", "SPLG"],
        "strategy": "growth",
        "risk": "moderate",
        "tip": "In a taxable account, favor tax-efficient ETFs and hold long-term (>1yr) for lower capital gains tax rates.",
    },
    "roth_ira": {
        "label": "Roth IRA",
        "description": "Tax-free growth — ideal for high-growth investments since gains are never taxed.",
        "prefer_etfs": ["QQQ", "VGT", "SOXX", "SMH", "ARKK", "VOO", "VTI"],
        "strategy": "aggressive_growth",
        "risk": "higher",
        "tip": "Roth IRA grows tax-free! Put your highest-growth picks here — tech ETFs, growth stocks. You'll never pay taxes on the gains.",
    },
    "traditional_ira": {
        "label": "Traditional IRA",
        "description": "Tax-deferred growth — great for dividend stocks and bonds (dividends aren't taxed yearly).",
        "prefer_etfs": ["SCHD", "VYM", "HDV", "DVY", "VIG", "AGG", "BND", "JEPI"],
        "strategy": "income",
        "risk": "moderate",
        "tip": "Traditional IRA defers taxes, so dividend-heavy investments work great here — you won't pay tax on dividends until withdrawal.",
    },
    "401k": {
        "label": "401(k)",
        "description": "Employer-sponsored retirement — typically limited to funds/ETFs. Focus on long-term steady growth.",
        "prefer_etfs": ["VOO", "VTI", "SPY", "BND", "AGG", "VEA", "VWO", "VT"],
        "strategy": "steady_growth",
        "risk": "low_to_moderate",
        "tip": "For 401(k), keep it simple — broad index funds like VOO or VTI. Match your employer's contribution first (free money!).",
    },
    "hsa": {
        "label": "HSA",
        "description": "Triple tax advantage — invest for decades. Best long-term growth vehicle available.",
        "prefer_etfs": ["VTI", "VOO", "QQQ", "VGT", "SOXX"],
        "strategy": "aggressive_growth",
        "risk": "higher",
        "tip": "HSA has a triple tax advantage (deduction + tax-free growth + tax-free withdrawal for medical). Invest aggressively for the long term!",
    },
}


def _get_all_scans() -> tuple[list[dict], list[dict]]:
    """Shared scan results for all account types."""
    cache_key = "all"
    if cache_key in _all_scans_cache:
        return _all_scans_cache[cache_key]

    all_tickers = get_sp500_tickers()
    etf_tickers = get_etf_tickers()
    etf_set = set(etf_tickers)

    scan_pool = list(dict.fromkeys(all_tickers[:200] + etf_tickers[:80]))
    stock_data = _safe_download(scan_pool, period="1y", interval="1d")

    stock_results = []
    etf_results = []
    for tk, df in stock_data.items():
        try:
            if len(df) < 60:
                continue
            scan = quick_scan_stock(tk, df)
            if scan and scan["score"] >= 1:
                scan["name"] = get_ticker_name(tk)
                scan["is_etf"] = tk in etf_set
                if tk in etf_set:
                    etf_results.append(scan)
                else:
                    stock_results.append(scan)
        except Exception:
            continue

    stock_results.sort(key=lambda x: x["score"], reverse=True)
    etf_results.sort(key=lambda x: x["score"], reverse=True)

    _all_scans_cache[cache_key] = (stock_results, etf_results)
    return stock_results, etf_results


def get_recommendations(account_type: str = "individual") -> dict:
    profile = ACCOUNT_PROFILES.get(account_type, ACCOUNT_PROFILES["individual"])
    stock_results, etf_results = _get_all_scans()

    preferred_tickers = set(profile["prefer_etfs"])
    preferred = [e for e in etf_results if e["ticker"] in preferred_tickers]
    other_etfs = [e for e in etf_results if e["ticker"] not in preferred_tickers]

    if profile["strategy"] == "aggressive_growth":
        picks = preferred[:4] + stock_results[:6] + other_etfs[:2]
    elif profile["strategy"] == "income":
        picks = preferred[:5] + stock_results[:4] + other_etfs[:3]
    elif profile["strategy"] == "steady_growth":
        picks = preferred[:5] + stock_results[:4] + other_etfs[:3]
    else:
        picks = stock_results[:6] + preferred[:3] + other_etfs[:3]

    picks.sort(key=lambda x: x["score"], reverse=True)
    picks = picks[:12]

    return {
        "picks": picks,
        "profile": {
            "type": account_type,
            "label": profile["label"],
            "description": profile["description"],
            "risk": profile["risk"],
            "strategy": profile["strategy"],
            "tip": profile["tip"],
        },
    }


# ── Smart Allocation ─────────────────────────────────────────────────────────

_STRATEGY_WEIGHTS = {
    "aggressive_growth": {"etf": 0.40, "stock": 0.60},
    "income":            {"etf": 0.65, "stock": 0.35},
    "steady_growth":     {"etf": 0.70, "stock": 0.30},
    "growth":            {"etf": 0.45, "stock": 0.55},
}


def _ensure_preferred_etfs(preferred_tickers: list[str], etf_map: dict, label: str) -> list[dict]:
    """Make sure preferred ETFs have entries even if the scan missed them."""
    result = []
    for tk in preferred_tickers:
        if tk in etf_map:
            result.append(etf_map[tk])
        else:
            name = get_ticker_name(tk)
            try:
                fi = yf.Ticker(tk).fast_info
                price = float(getattr(fi, "last_price", 0) or 0)
            except Exception:
                price = 0
            if price > 0:
                result.append({
                    "ticker": tk, "name": name, "price": round(price, 2),
                    "score": 3, "is_etf": True,
                    "reasons": [f"Core {label} holding"],
                    "momentum_20d": 0, "rsi": 50, "volatility": 0,
                })
    return result


def get_allocation(amount: float, account_type: str = "individual",
                   num_positions: int = 0) -> dict:
    """Build a portfolio. num_positions=0 means auto-scale based on amount."""
    profile = ACCOUNT_PROFILES.get(account_type, ACCOUNT_PROFILES["individual"])
    stock_results, etf_results = _get_all_scans()
    strategy = profile["strategy"]
    weights = _STRATEGY_WEIGHTS.get(strategy, _STRATEGY_WEIGHTS["growth"])
    etf_weight = weights["etf"]
    stock_weight = weights["stock"]

    etf_map = {e["ticker"]: e for e in etf_results}
    preferred = _ensure_preferred_etfs(profile["prefer_etfs"], etf_map, profile["label"])
    pref_set = set(profile["prefer_etfs"])
    other_etfs = [e for e in etf_results if e["ticker"] not in pref_set]

    if num_positions < 1:
        if amount < 100:
            num_positions = 2
        elif amount < 300:
            num_positions = 3
        elif amount < 500:
            num_positions = 4
        elif amount < 1000:
            num_positions = 5
        elif amount < 2000:
            num_positions = 6
        elif amount < 5000:
            num_positions = 7
        elif amount < 10000:
            num_positions = 8
        else:
            num_positions = min(12, 4 + int(amount // 2500))

    target_etf = max(1, round(num_positions * etf_weight))
    target_stock = num_positions - target_etf

    etf_pool_ranked = preferred + [e for e in other_etfs if e["ticker"] not in pref_set]
    stock_pool_ranked = list(stock_results)

    seen: set[str] = set()
    etf_picks: list[dict] = []
    for e in etf_pool_ranked:
        if e["ticker"] not in seen and e.get("price", 0) > 0:
            seen.add(e["ticker"])
            etf_picks.append(e)
        if len(etf_picks) >= target_etf:
            break

    stock_picks: list[dict] = []
    for s in stock_pool_ranked:
        if s["ticker"] not in seen and s.get("price", 0) > 0:
            seen.add(s["ticker"])
            stock_picks.append(s)
        if len(stock_picks) >= target_stock:
            break

    # Fill remaining slots if one side came up short
    shortfall = num_positions - len(etf_picks) - len(stock_picks)
    if shortfall > 0 and len(stock_picks) < target_stock:
        for e in etf_pool_ranked:
            if e["ticker"] not in seen and e.get("price", 0) > 0:
                seen.add(e["ticker"])
                etf_picks.append(e)
                shortfall -= 1
            if shortfall <= 0:
                break
    if shortfall > 0 and len(etf_picks) < target_etf:
        for s in stock_pool_ranked:
            if s["ticker"] not in seen and s.get("price", 0) > 0:
                seen.add(s["ticker"])
                stock_picks.append(s)
                shortfall -= 1
            if shortfall <= 0:
                break

    if not etf_picks and not stock_picks:
        return {"allocations": [], "total": amount, "num_positions": num_positions,
                "profile": profile["label"], "strategy": strategy, "tip": profile["tip"]}

    actual_etf = len(etf_picks)
    actual_stock = len(stock_picks)
    total_picks = actual_etf + actual_stock
    if actual_stock == 0:
        etf_weight, stock_weight = 1.0, 0.0
    elif actual_etf == 0:
        stock_weight, etf_weight = 1.0, 0.0
    else:
        etf_weight = actual_etf / total_picks
        stock_weight = actual_stock / total_picks

    def _distribute(pool: float, items: list[dict]) -> list[dict]:
        if not items:
            return []
        total_score = sum(max(i["score"], 1) for i in items)
        out = []
        for item in items:
            w = max(item["score"], 1) / total_score
            alloc = round(pool * w, 2)
            if alloc < 1:
                continue
            shares = alloc / item["price"] if item["price"] > 0 else 0
            out.append({
                "ticker": item["ticker"],
                "name": item["name"],
                "price": item["price"],
                "score": item["score"],
                "is_etf": item.get("is_etf", False),
                "amount": alloc,
                "shares": round(shares, 4),
                "pct": round(alloc / amount * 100, 1),
                "reasons": item.get("reasons", [])[:2],
                "momentum_20d": item.get("momentum_20d", 0),
            })
        return out

    allocations = _distribute(amount * etf_weight, etf_picks) + \
                  _distribute(amount * stock_weight, stock_picks)
    allocations.sort(key=lambda x: x["amount"], reverse=True)

    actual = sum(a["amount"] for a in allocations)
    if allocations and abs(actual - amount) > 0.01:
        diff = round(amount - actual, 2)
        allocations[0]["amount"] = round(allocations[0]["amount"] + diff, 2)
        allocations[0]["pct"] = round(allocations[0]["amount"] / amount * 100, 1)
        if allocations[0]["price"] > 0:
            allocations[0]["shares"] = round(allocations[0]["amount"] / allocations[0]["price"], 4)

    return {
        "allocations": allocations,
        "total": amount,
        "num_positions": num_positions,
        "account_type": account_type,
        "profile": profile["label"],
        "strategy": strategy,
        "tip": profile["tip"],
    }


# ── Market Banner ────────────────────────────────────────────────────────────

def get_market_banner() -> list[dict]:
    cache_key = "banner"
    if cache_key in _banner_cache:
        return _banner_cache[cache_key]

    items = []
    for symbol, name in INDICES.items():
        try:
            t = yf.Ticker(symbol)
            hist = t.history(period="5d")
            if hist.empty:
                continue
            price = float(hist["Close"].iloc[-1])
            prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else price
            change = price - prev
            change_pct = (change / prev * 100) if prev else 0
            items.append({
                "symbol": symbol,
                "name": name,
                "price": round(price, 2),
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
            })
        except Exception:
            continue

    _banner_cache[cache_key] = items
    return items


# ═══════════════════════════════════════════════════════════════════════════════
# Crypto Markets (via CoinGecko free API)
# ═══════════════════════════════════════════════════════════════════════════════

_COINGECKO_MARKETS = (
    "https://api.coingecko.com/api/v3/coins/markets"
    "?vs_currency=usd&order=market_cap_desc&per_page=50&page=1"
    "&sparkline=true&price_change_percentage=24h"
)


def _fetch_top_cryptos() -> list[dict]:
    """Fetch top 50 cryptos by market cap from CoinGecko. Cached for 30 min."""
    cache_key = "cryptos"
    if cache_key in _crypto_cache:
        return _crypto_cache[cache_key]

    try:
        req = urllib.request.Request(_COINGECKO_MARKETS, headers={"User-Agent": "StockVisionPro/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode())
    except Exception as e:
        log.warning("CoinGecko fetch failed: %s", e)
        return _crypto_cache.get(cache_key, [])

    coins = []
    for c in raw:
        coins.append({
            "id": c.get("id", ""),
            "symbol": c.get("symbol", "").upper(),
            "name": c.get("name", ""),
            "image": c.get("image", ""),
            "current_price": c.get("current_price"),
            "market_cap": c.get("market_cap"),
            "market_cap_rank": c.get("market_cap_rank"),
            "price_change_24h": c.get("price_change_24h"),
            "price_change_pct_24h": c.get("price_change_percentage_24h"),
            "total_volume": c.get("total_volume"),
            "high_24h": c.get("high_24h"),
            "low_24h": c.get("low_24h"),
            "sparkline_7d": (c.get("sparkline_in_7d") or {}).get("price", []),
            "yf_ticker": f"{c.get('symbol', '').upper()}-USD",
        })

    _crypto_cache[cache_key] = coins
    return coins


def get_crypto_top_movers() -> dict:
    """Return top gainers, losers, and market cap leaders for crypto."""
    cryptos = _fetch_top_cryptos()
    if not cryptos:
        return {"all": [], "gainers": [], "losers": [], "market_cap": []}

    valid = [c for c in cryptos if c.get("price_change_pct_24h") is not None]
    by_change = sorted(valid, key=lambda c: c["price_change_pct_24h"], reverse=True)
    by_mcap = sorted(cryptos, key=lambda c: c.get("market_cap") or 0, reverse=True)

    return {
        "all": cryptos,
        "gainers": by_change[:10],
        "losers": by_change[-10:][::-1],
        "market_cap": by_mcap[:10],
    }


def crypto_search_suggestions(query: str, limit: int = 8) -> list[dict]:
    """Filter cached crypto list by symbol/name prefix for autocomplete."""
    q = query.upper().strip()
    if not q:
        return []

    cryptos = _fetch_top_cryptos()
    exact, prefix, name_match = [], [], []

    for c in cryptos:
        sym = c["symbol"]
        name_up = c["name"].upper()
        if sym == q:
            exact.append(c)
        elif sym.startswith(q):
            prefix.append(c)
        elif name_up.startswith(q) or q in name_up:
            name_match.append(c)

    ranked = exact + prefix + name_match
    return [
        {"ticker": c["yf_ticker"], "name": c["name"], "symbol": c["symbol"], "image": c["image"]}
        for c in ranked[:limit]
    ]
