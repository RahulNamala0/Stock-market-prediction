import pandas as pd
import numpy as np
from prophet import Prophet
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from cachetools import TTLCache
import logging
import warnings

logging.getLogger("cmdstanpy").setLevel(logging.WARNING)
logging.getLogger("prophet").setLevel(logging.WARNING)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

_pred_cache = TTLCache(maxsize=100, ttl=3600)

HORIZON_DAYS = {
    "1mo": 30,
    "3mo": 90,
    "6mo": 180,
    "1yr": 365,
    "2yr": 730,
    "5yr": 1825,
}



# ── Technical Indicators ─────────────────────────────────────────────────────

def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def compute_macd(series: pd.Series) -> tuple[pd.Series, pd.Series]:
    ema12 = series.ewm(span=12, adjust=False).mean()
    ema26 = series.ewm(span=26, adjust=False).mean()
    macd_line = ema12 - ema26
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    return macd_line, signal_line


def compute_bollinger(series: pd.Series, period: int = 20) -> tuple[pd.Series, pd.Series, pd.Series]:
    sma = series.rolling(window=period).mean()
    std = series.rolling(window=period).std()
    return sma + 2 * std, sma, sma - 2 * std


def compute_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    tr1 = high - low
    tr2 = (high - close.shift()).abs()
    tr3 = (low - close.shift()).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / period, min_periods=period).mean()


def compute_stochastic(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    lowest = low.rolling(window=period).min()
    highest = high.rolling(window=period).max()
    return ((close - lowest) / (highest - lowest).replace(0, np.nan)) * 100


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    close, high, low, volume = df["Close"], df["High"], df["Low"], df["Volume"]

    out["rsi"] = compute_rsi(close, 14)
    macd_line, macd_signal = compute_macd(close)
    out["macd_hist"] = macd_line - macd_signal
    bb_upper, _, bb_lower = compute_bollinger(close, 20)
    bb_width = bb_upper - bb_lower
    out["bb_position"] = ((close - bb_lower) / bb_width.replace(0, np.nan)).clip(-0.5, 1.5)
    out["atr_pct"] = compute_atr(high, low, close, 14) / close * 100
    out["stoch_k"] = compute_stochastic(high, low, close, 14)

    for w in [5, 10, 20, 50, 200]:
        sma = close.rolling(window=w).mean()
        out[f"sma_{w}_ratio"] = close / sma.replace(0, np.nan)

    vol_sma20 = volume.rolling(window=20).mean()
    out["vol_ratio"] = volume / vol_sma20.replace(0, np.nan)
    out["return_5d"] = close.pct_change(5) * 100
    out["return_20d"] = close.pct_change(20) * 100
    out["volatility_20d"] = close.pct_change().rolling(20).std() * np.sqrt(252) * 100
    return out


# ── Signal Analysis ──────────────────────────────────────────────────────────

def analyze_signals(features: pd.DataFrame, current_price: float, predicted_price: float) -> dict:
    latest = features.iloc[-1]
    signals = {}
    score = 0
    total_weight = 0

    rsi = latest.get("rsi", 50)
    if rsi < 30:
        signals["rsi"] = {"value": round(rsi, 1), "signal": "Oversold — bullish reversal likely", "bias": "bullish"}
        score += 2
    elif rsi < 40:
        signals["rsi"] = {"value": round(rsi, 1), "signal": "Approaching oversold", "bias": "slightly_bullish"}
        score += 1
    elif rsi > 70:
        signals["rsi"] = {"value": round(rsi, 1), "signal": "Overbought — correction possible", "bias": "bearish"}
        score -= 2
    elif rsi > 60:
        signals["rsi"] = {"value": round(rsi, 1), "signal": "Approaching overbought", "bias": "slightly_bearish"}
        score -= 1
    else:
        signals["rsi"] = {"value": round(rsi, 1), "signal": "Neutral zone", "bias": "neutral"}
    total_weight += 2

    macd_h = latest.get("macd_hist", 0)
    prev_macd_h = features["macd_hist"].iloc[-2] if len(features) > 1 else 0
    if macd_h > 0 and prev_macd_h <= 0:
        signals["macd"] = {"value": round(macd_h, 3), "signal": "Bullish crossover", "bias": "bullish"}
        score += 2
    elif macd_h < 0 and prev_macd_h >= 0:
        signals["macd"] = {"value": round(macd_h, 3), "signal": "Bearish crossover", "bias": "bearish"}
        score -= 2
    elif macd_h > 0:
        signals["macd"] = {"value": round(macd_h, 3), "signal": "Bullish momentum", "bias": "slightly_bullish"}
        score += 1
    else:
        signals["macd"] = {"value": round(macd_h, 3), "signal": "Bearish momentum", "bias": "slightly_bearish"}
        score -= 1
    total_weight += 2

    sma50_r = latest.get("sma_50_ratio", 1)
    sma200_r = latest.get("sma_200_ratio", 1)
    if sma50_r > 1 and sma200_r > 1:
        signals["trend"] = {"value": "Above 50 & 200 SMA", "signal": "Strong uptrend", "bias": "bullish"}
        score += 3
    elif sma50_r > 1:
        signals["trend"] = {"value": "Above 50, below 200 SMA", "signal": "Recovery phase", "bias": "slightly_bullish"}
        score += 1
    elif sma50_r < 1 and sma200_r < 1:
        signals["trend"] = {"value": "Below 50 & 200 SMA", "signal": "Downtrend", "bias": "bearish"}
        score -= 3
    else:
        signals["trend"] = {"value": "Below 50, above 200 SMA", "signal": "Weakening", "bias": "slightly_bearish"}
        score -= 1
    total_weight += 3

    sma10_r = latest.get("sma_10_ratio", 1)
    sma20_r = latest.get("sma_20_ratio", 1)
    if sma10_r > sma20_r > 1:
        signals["ma_cross"] = {"value": "Short MAs aligned up", "signal": "Bullish alignment", "bias": "bullish"}
        score += 2
    elif sma10_r < sma20_r < 1:
        signals["ma_cross"] = {"value": "Short MAs aligned down", "signal": "Bearish alignment", "bias": "bearish"}
        score -= 2
    else:
        signals["ma_cross"] = {"value": "Mixed", "signal": "No clear cross signal", "bias": "neutral"}
    total_weight += 2

    bb_pos = latest.get("bb_position", 0.5)
    if bb_pos < 0.1:
        signals["bollinger"] = {"value": round(bb_pos, 2), "signal": "Near lower band — potential bounce", "bias": "bullish"}
        score += 1
    elif bb_pos > 0.9:
        signals["bollinger"] = {"value": round(bb_pos, 2), "signal": "Near upper band — stretched", "bias": "bearish"}
        score -= 1
    else:
        signals["bollinger"] = {"value": round(bb_pos, 2), "signal": "Mid-range", "bias": "neutral"}
    total_weight += 1

    vol_ratio = latest.get("vol_ratio", 1)
    signals["volume"] = {"value": f"{vol_ratio:.1f}x avg", "signal": "High volume" if vol_ratio > 1.5 else "Low volume" if vol_ratio < 0.5 else "Normal volume", "bias": "neutral"}
    total_weight += 1

    pred_change = ((predicted_price - current_price) / current_price) * 100
    if pred_change > 10:
        signals["forecast"] = {"value": f"{pred_change:+.1f}%", "signal": "Strong upside predicted", "bias": "bullish"}
        score += 3
    elif pred_change > 3:
        signals["forecast"] = {"value": f"{pred_change:+.1f}%", "signal": "Moderate upside predicted", "bias": "slightly_bullish"}
        score += 2
    elif pred_change < -10:
        signals["forecast"] = {"value": f"{pred_change:+.1f}%", "signal": "Strong downside predicted", "bias": "bearish"}
        score -= 3
    elif pred_change < -3:
        signals["forecast"] = {"value": f"{pred_change:+.1f}%", "signal": "Moderate downside predicted", "bias": "slightly_bearish"}
        score -= 2
    else:
        signals["forecast"] = {"value": f"{pred_change:+.1f}%", "signal": "Sideways predicted", "bias": "neutral"}
    total_weight += 3

    stoch = latest.get("stoch_k", 50)
    if stoch < 20:
        signals["stochastic"] = {"value": round(stoch, 1), "signal": "Oversold", "bias": "bullish"}
        score += 1
    elif stoch > 80:
        signals["stochastic"] = {"value": round(stoch, 1), "signal": "Overbought", "bias": "bearish"}
        score -= 1
    else:
        signals["stochastic"] = {"value": round(stoch, 1), "signal": "Neutral", "bias": "neutral"}
    total_weight += 1

    normalized_score = (score / total_weight) * 100 if total_weight > 0 else 0
    if normalized_score > 25:
        rec = "STRONG BUY"
    elif normalized_score > 10:
        rec = "BUY"
    elif normalized_score < -25:
        rec = "STRONG SELL"
    elif normalized_score < -10:
        rec = "SELL"
    else:
        rec = "HOLD"

    return {
        "recommendation": rec,
        "score": round(normalized_score, 1),
        "signals": signals,
        "volatility": round(latest.get("volatility_20d", 0), 1),
        "momentum_5d": round(latest.get("return_5d", 0), 2),
        "momentum_20d": round(latest.get("return_20d", 0), 2),
    }


# ── Prophet Model ────────────────────────────────────────────────────────────

def train_prophet(df: pd.DataFrame, forecast_days: int) -> pd.DataFrame:
    prophet_df = df[["Close"]].copy().reset_index()
    prophet_df.columns = ["ds", "y"]
    prophet_df["ds"] = pd.to_datetime(prophet_df["ds"])
    prophet_df = prophet_df.dropna()
    if len(prophet_df) < 60:
        return pd.DataFrame()

    prophet_df["y"] = np.log(prophet_df["y"])

    returns = prophet_df["y"].diff().dropna()
    recent_returns = returns.iloc[-252:] if len(returns) > 252 else returns
    vol = recent_returns.std() * np.sqrt(252)
    cps = float(np.clip(vol * 0.4, 0.01, 0.20))

    n_pts = len(prophet_df)
    model = Prophet(
        daily_seasonality=False,
        weekly_seasonality=True,
        yearly_seasonality=True,
        seasonality_mode="additive",
        changepoint_prior_scale=cps,
        seasonality_prior_scale=10,
        changepoint_range=0.95,
        n_changepoints=min(50, n_pts // 8),
        interval_width=0.90,
        growth="linear",
    )
    model.add_seasonality(name="monthly", period=30.5, fourier_order=5)
    model.add_seasonality(name="quarterly", period=91.25, fourier_order=3)
    model.fit(prophet_df)

    future = model.make_future_dataframe(periods=forecast_days)
    forecast = model.predict(future)

    forecast["yhat"] = np.exp(forecast["yhat"])
    forecast["yhat_lower"] = np.exp(forecast["yhat_lower"])
    forecast["yhat_upper"] = np.exp(forecast["yhat_upper"])
    return forecast


# ── Monte Carlo Simulation ───────────────────────────────────────────────────

def monte_carlo_gbm(
    current_price: float,
    daily_drift: float,
    daily_vol: float,
    days: int,
    n_paths: int = 500,
    seed: int | None = 42,
) -> np.ndarray:
    """
    Geometric Brownian Motion simulation.
    Returns array of shape (n_paths, days) with simulated price paths.
    """
    rng = np.random.default_rng(seed)
    dt = 1.0
    paths = np.zeros((n_paths, days))
    paths[:, 0] = current_price

    for t in range(1, days):
        z = rng.standard_normal(n_paths)
        paths[:, t] = paths[:, t - 1] * np.exp(
            (daily_drift - 0.5 * daily_vol ** 2) * dt + daily_vol * np.sqrt(dt) * z
        )
    return paths


def blend_forecast(
    prophet_trend: np.ndarray,
    mc_paths: np.ndarray,
    blend_weight: float = 0.6,
    band_pct: tuple[float, float] = (10, 90),
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Blend Prophet's trend with Monte Carlo volatility.
    Returns (median_path, lower_band, upper_band) — single prediction line + confidence band.
    """
    n_paths, days = mc_paths.shape

    mc_ratios = mc_paths / mc_paths[:, 0:1]
    prophet_ratios = prophet_trend / prophet_trend[0]

    blended = np.zeros_like(mc_paths)
    for i in range(n_paths):
        blended[i] = prophet_trend[0] * (
            blend_weight * prophet_ratios + (1 - blend_weight) * mc_ratios[i]
        )

    median_endpoint = np.median(blended[:, -1])
    diffs = np.abs(blended[:, -1] - median_endpoint)
    best_idx = int(np.argmin(diffs))
    median_path = blended[best_idx]

    lower = np.percentile(blended, band_pct[0], axis=0)
    upper = np.percentile(blended, band_pct[1], axis=0)

    return median_path, lower, upper


# ── XGBoost Model ────────────────────────────────────────────────────────────

def _build_xgb_features(df: pd.DataFrame) -> pd.DataFrame:
    """Extended feature set for XGBoost: technical indicators + multi-scale returns."""
    feat = build_features(df)
    close = df["Close"]
    for w in [1, 2, 3, 5, 10, 21, 63]:
        feat[f"logret_{w}d"] = np.log(close / close.shift(w))
    feat["high_low_pct"] = (df["High"] - df["Low"]) / close * 100
    feat["close_open_pct"] = (close - df["Open"]) / df["Open"] * 100
    feat["vol_change"] = df["Volume"].pct_change(5)
    feat["price_range_20d"] = (close.rolling(20).max() - close.rolling(20).min()) / close * 100
    return feat


def train_xgboost_forecast(
    df: pd.DataFrame,
    forecast_days: int,
    step: int = 5,
) -> np.ndarray | None:
    """
    Train XGBoost on technical features to predict N-day forward returns.
    Uses expanding-window training. Returns predicted price path.
    """
    if len(df) < 504:
        return None

    features = _build_xgb_features(df)
    close = df["Close"]
    target = close.pct_change(step).shift(-step)
    target.name = "fwd_return"

    combined = features.join(target).dropna()
    if len(combined) < 252:
        return None

    X = combined.drop(columns=["fwd_return"])
    y = combined["fwd_return"]
    col_names = list(X.columns)

    train_size = len(X) - min(252, len(X) // 4)
    X_train, y_train = X.iloc[:train_size], y.iloc[:train_size]

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)

    model = GradientBoostingRegressor(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.08,
        subsample=0.8,
        max_features=0.8,
        random_state=42,
    )
    model.fit(X_train_s, y_train)

    current_price = float(close.iloc[-1])
    last_features = features.iloc[-1:].values
    last_features_s = scaler.transform(last_features)

    path = [current_price]
    current_feat = last_features_s.copy()

    n_steps = forecast_days // step + 1
    for _ in range(n_steps):
        pred_return = float(model.predict(current_feat)[0])
        pred_return = np.clip(pred_return, -0.15, 0.15)
        new_price = path[-1] * (1 + pred_return)
        path.append(new_price)

    xs = np.linspace(0, forecast_days, len(path))
    interp_xs = np.arange(forecast_days)
    interp_path = np.interp(interp_xs, xs, path)
    return interp_path


# ── Ensemble Prediction ──────────────────────────────────────────────────────

def ensemble_predict(
    df: pd.DataFrame,
    forecast_days: int,
    prophet_weight: float = 0.5,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    """
    Blend Prophet (trend/seasonality) with GBR (momentum/mean-reversion).
    For long horizons (>1yr), GBR weight is reduced since chained short-term
    predictions compound errors over time.
    Returns (median_path, lower_band, upper_band, prophet_pred).
    """
    max_train = min(len(df), 252 * 10)
    train_df = df.iloc[-max_train:]

    forecast = train_prophet(train_df, forecast_days)
    if forecast.empty:
        return None

    last_date = pd.Timestamp(train_df.index[-1])
    future_mask = forecast["ds"] > last_date
    prophet_pred = forecast[future_mask]["yhat"].values[:forecast_days]
    prophet_upper = forecast[future_mask]["yhat_upper"].values[:forecast_days]
    prophet_lower = forecast[future_mask]["yhat_lower"].values[:forecast_days]

    if len(prophet_pred) == 0:
        return None

    current_price = float(train_df["Close"].iloc[-1])
    log_returns = np.log(train_df["Close"] / train_df["Close"].shift(1)).dropna()
    daily_drift = float(log_returns.mean())
    long_vol = float(log_returns.std())
    recent_vol = float(log_returns.iloc[-60:].std()) if len(log_returns) > 60 else long_vol
    daily_vol = max(long_vol, recent_vol)

    mc_paths = monte_carlo_gbm(current_price, daily_drift, daily_vol, len(prophet_pred), n_paths=300)

    if forecast_days <= 365:
        pw = prophet_weight
    elif forecast_days <= 730:
        pw = 0.75
    else:
        pw = 0.90

    xgb_path = train_xgboost_forecast(df, len(prophet_pred)) if forecast_days <= 730 else None

    if xgb_path is not None and len(xgb_path) >= len(prophet_pred):
        xgb_path = xgb_path[:len(prophet_pred)]
        blended = pw * prophet_pred + (1 - pw) * xgb_path
    else:
        blended = prophet_pred

    mc_ratios = mc_paths / mc_paths[:, 0:1]
    blended_paths = np.zeros_like(mc_paths)
    blended_ratio = blended / blended[0] if blended[0] != 0 else np.ones_like(blended)
    mc_blend = 0.3 if forecast_days <= 365 else 0.4
    for i in range(mc_paths.shape[0]):
        blended_paths[i] = blended[0] * ((1 - mc_blend) * blended_ratio + mc_blend * mc_ratios[i])

    median_endpoint = np.median(blended_paths[:, -1])
    diffs = np.abs(blended_paths[:, -1] - median_endpoint)
    best_idx = int(np.argmin(diffs))
    median_path = blended_paths[best_idx]

    mc_lower = np.percentile(blended_paths, 5, axis=0)
    mc_upper = np.percentile(blended_paths, 95, axis=0)
    lower_band = np.minimum(prophet_lower[:len(mc_lower)], mc_lower)
    upper_band = np.maximum(prophet_upper[:len(mc_upper)], mc_upper)

    # Cap bands to prevent exponential divergence on long horizons
    years = forecast_days / 252
    max_band_pct = min(0.4 + 0.25 * np.sqrt(years), 1.2)
    upper_cap = median_path * (1 + max_band_pct)
    lower_floor = median_path * max(1 - max_band_pct, 0.05)
    upper_band = np.minimum(upper_band, upper_cap)
    lower_band = np.maximum(lower_band, lower_floor)

    return median_path, lower_band, upper_band, prophet_pred


# ── Buy / Sell Timing ────────────────────────────────────────────────────────

def compute_buy_sell_timing(
    median_path: np.ndarray,
    dates: list[str],
    idx: list[int],
    current_price: float,
    recommendation: str,
    change_pct: float,
) -> dict:
    """
    Find optimal buy/sell points on the forecast curve.
    The action is aligned with the overall recommendation to avoid contradictions.
    """
    prices = np.array([median_path[i] for i in idx])
    date_labels = [dates[i] for i in idx]
    n = len(prices)

    if n < 3:
        return {"action": "HOLD", "buy_date": None, "sell_date": None, "buy_price": None, "sell_price": None, "strategy": "Not enough forecast data."}

    window = max(3, n // 15)
    if window % 2 == 0:
        window += 1
    smoothed = pd.Series(prices).rolling(window, center=True, min_periods=1).mean().values

    min_idx = int(np.argmin(smoothed))
    max_idx = int(np.argmax(smoothed))

    buy_price = round(float(prices[min_idx]), 2)
    sell_price = round(float(prices[max_idx]), 2)
    buy_date = date_labels[min_idx]
    sell_date = date_labels[max_idx]

    near_term_len = max(3, n // 5)
    near_low = float(np.min(smoothed[:near_term_len]))
    dip_from_now = (near_low - current_price) / current_price * 100

    is_bullish = recommendation in ("STRONG BUY", "BUY")
    is_bearish = recommendation in ("STRONG SELL", "SELL")

    if is_bearish:
        action = "SELL NOW"
        if max_idx < min_idx and max_idx < near_term_len:
            strategy = f"Sell before the predicted decline. A near-term peak of ~${sell_price} may be reached around {sell_date}, after which the model forecasts a drop to ~${buy_price} by {buy_date}."
        else:
            strategy = f"The model predicts a {abs(change_pct):.1f}% decline ahead. Consider exiting your position. If you want to re-enter later, watch for a potential low of ~${buy_price} around {buy_date}."
    elif is_bullish:
        if dip_from_now < -3 and min_idx < max_idx:
            action = "BUY NOW"
            strategy = f"Buy now and accumulate. A short-term dip to ~${buy_price} is possible around {buy_date} — use it to add more. Target price ~${sell_price} around {sell_date}."
        else:
            action = "BUY NOW"
            strategy = f"Price is near a predicted low. Buy now and hold for a target of ~${sell_price} around {sell_date} — a potential +{((sell_price - current_price) / current_price * 100):.1f}% gain."
    else:
        action = "HOLD"
        if min_idx < max_idx:
            strategy = f"Neutral outlook. Watch for a dip to ~${buy_price} around {buy_date} as a potential buying opportunity, with upside to ~${sell_price} around {sell_date}."
        else:
            strategy = f"Neutral outlook. A near-term high of ~${sell_price} may be reached around {sell_date}. Consider taking partial profits if the price approaches that level."

    return {
        "action": action,
        "buy_date": buy_date,
        "sell_date": sell_date,
        "buy_price": buy_price,
        "sell_price": sell_price,
        "potential_gain": round((sell_price - buy_price) / buy_price * 100, 2) if buy_price > 0 else 0,
        "strategy": strategy,
    }


# ── Quick Scan for Recommendations ──────────────────────────────────────────

_rec_cache = TTLCache(maxsize=1, ttl=1800)


def quick_scan_stock(ticker: str, hist_df: pd.DataFrame) -> dict | None:
    """Fast analysis — technicals + momentum-based prediction estimate for recommendations."""
    if hist_df is None or hist_df.empty or len(hist_df) < 60:
        return None

    close = hist_df["Close"]
    current_price = float(close.iloc[-1])

    features = build_features(hist_df)
    latest = features.iloc[-1]

    rsi = latest.get("rsi", 50)
    macd_h = latest.get("macd_hist", 0)
    bb_pos = latest.get("bb_position", 0.5)
    sma50_r = latest.get("sma_50_ratio", 1)
    sma200_r = latest.get("sma_200_ratio", 1)
    stoch = latest.get("stoch_k", 50)
    vol = latest.get("volatility_20d", 0)
    mom_5d = latest.get("return_5d", 0)
    mom_20d = latest.get("return_20d", 0)

    score = 0
    reasons = []

    # Fast momentum-based prediction estimate (no model training needed)
    mom_score = 0
    if mom_20d > 3 and mom_5d > 0:
        mom_score = 2
    elif mom_20d > 0 and mom_5d > 0 and sma50_r > 1:
        mom_score = 1
    elif mom_20d < -3 and mom_5d < 0:
        mom_score = -2
    elif mom_20d < 0 and mom_5d < 0 and sma50_r < 1:
        mom_score = -1

    if mom_score > 1:
        score += 2
        reasons.append(f"Momentum signals predict continued upside (+{mom_20d:.1f}% last 20d)")
    elif mom_score < -1:
        score -= 2

    if sma50_r > 1 and sma200_r > 1:
        score += 3
        reasons.append("Strong uptrend — price above 50-day and 200-day moving averages")
    elif sma50_r > 1:
        score += 1
        reasons.append("Recovery phase — above 50-day SMA")
    elif sma50_r < 1 and sma200_r < 1:
        score -= 3

    if rsi < 35:
        score += 2
        reasons.append(f"RSI at {rsi:.0f} indicates oversold — potential bounce opportunity")
    elif rsi > 65:
        score -= 1

    if macd_h > 0:
        score += 1
        reasons.append("MACD showing bullish momentum")
    else:
        score -= 1

    if bb_pos < 0.2:
        score += 1
        reasons.append("Near lower Bollinger Band — potential value entry point")

    if stoch < 25:
        score += 1
        reasons.append(f"Stochastic at {stoch:.0f} — oversold territory")

    if mom_20d > 5:
        score += 1
        reasons.append(f"Strong 20-day momentum (+{mom_20d:.1f}%)")
    elif mom_20d > 0:
        reasons.append(f"Positive 20-day momentum (+{mom_20d:.1f}%)")

    three_month_ago = max(0, len(close) - 63)
    three_month_return = (current_price / float(close.iloc[three_month_ago]) - 1) * 100
    if three_month_return > 10:
        score += 1
        reasons.append(f"Up {three_month_return:.1f}% in 3 months")

    if not reasons:
        reasons.append("Moderate technicals — no strong signals")

    return {
        "ticker": ticker,
        "price": round(current_price, 2),
        "score": score,
        "reasons": reasons[:4],
        "rsi": round(rsi, 1),
        "momentum_20d": round(mom_20d, 2),
        "volatility": round(vol, 1),
    }


# ── Main Entry Point ─────────────────────────────────────────────────────────

def _make_index(n: int, max_points: int = 150) -> list[int]:
    """Return indices to downsample an array of length n to at most max_points."""
    if n <= max_points:
        return list(range(n))
    step = max(1, n // max_points)
    idx = list(range(0, n, step))
    if idx[-1] != n - 1:
        idx.append(n - 1)
    return idx


def run_prediction(history_df: pd.DataFrame, horizon: str = "1yr", ticker: str = "") -> dict | None:
    if history_df is None or history_df.empty or len(history_df) < 90:
        return None

    forecast_days = HORIZON_DAYS.get(horizon, 365)
    current_price = float(history_df["Close"].iloc[-1])
    cache_key = f"{ticker}_{horizon}_{history_df.index[-1]}_{round(current_price, 2)}"
    if cache_key in _pred_cache:
        return _pred_cache[cache_key]

    features = build_features(history_df)

    ens = ensemble_predict(history_df, forecast_days)
    if ens is None:
        return None

    median, lower_band, upper_band, prophet_raw = ens

    last_actual_date = pd.Timestamp(history_df.index[-1])
    future_dates = pd.bdate_range(start=last_actual_date + pd.Timedelta(days=1), periods=forecast_days)
    prophet_dates = [d.strftime("%Y-%m-%d") for d in future_dates]

    n = min(len(median), len(prophet_dates))
    median = median[:n]
    lower_band = lower_band[:n]
    upper_band = upper_band[:n]

    idx = _make_index(n, 150)

    forecast_data = []
    for i_src in idx:
        forecast_data.append({
            "time": prophet_dates[i_src],
            "predicted": round(float(median[i_src]), 2),
            "upper": round(float(upper_band[i_src]), 2),
            "lower": round(float(lower_band[i_src]), 2),
        })

    predicted_price = float(median[-1])
    change_pct = ((predicted_price - current_price) / current_price) * 100

    interval_width = float((upper_band[-1] - lower_band[-1]) / current_price * 100)
    horizon_scale = {30: 3.0, 90: 2.0, 180: 1.2, 365: 0.7, 730: 0.4, 1825: 0.2}
    penalty = horizon_scale.get(forecast_days, 0.7)
    confidence = max(5, min(95, 100 - interval_width * penalty))

    analysis = analyze_signals(features, current_price, predicted_price)

    recent_n = min(60, len(history_df))
    recent = history_df.tail(recent_n)[["Close"]].copy()
    recent_list = [
        {"time": ix.strftime("%Y-%m-%d"), "close": round(float(row["Close"]), 2)}
        for ix, row in recent.iterrows()
    ]

    timing = compute_buy_sell_timing(
        median, prophet_dates[:n], idx, current_price,
        recommendation=analysis["recommendation"],
        change_pct=change_pct,
    )

    result = {
        "horizon": horizon,
        "forecast_days": forecast_days,
        "forecast": forecast_data,
        "recent_history": recent_list,
        "current_price": round(current_price, 2),
        "predicted_price": round(predicted_price, 2),
        "change_pct": round(change_pct, 2),
        "recommendation": analysis["recommendation"],
        "confidence": round(confidence, 1),
        "analysis": analysis,
        "timing": timing,
    }
    _pred_cache[cache_key] = result
    return result


# ── Backtesting ──────────────────────────────────────────────────────────────

_backtest_cache = TTLCache(maxsize=50, ttl=3600)

BACKTEST_WINDOWS = {"1mo": 30, "3mo": 90, "6mo": 180}


def _run_single_backtest(
    history_df: pd.DataFrame,
    test_days: int,
) -> dict | None:
    """Run a single backtest split and return raw metrics + series arrays."""
    if len(history_df) < test_days + 504:
        return None

    train_df = history_df.iloc[:-test_days].copy()
    actual_df = history_df.iloc[-test_days:].copy()
    cutoff_price = float(train_df["Close"].iloc[-1])

    ens = ensemble_predict(train_df, test_days, prophet_weight=0.5)
    if ens is None:
        return None

    pred_line, lower_band, upper_band, _ = ens

    actual_close = actual_df["Close"].values
    n = min(len(pred_line), len(actual_close))
    pred = pred_line[:n]
    upper = upper_band[:n]
    lower = lower_band[:n]
    actual = actual_close[:n]
    dates = [d.strftime("%Y-%m-%d") for d in actual_df.index[:n]]
    cutoff_date = pd.Timestamp(train_df.index[-1])

    return {
        "pred": pred, "actual": actual, "upper": upper, "lower": lower,
        "dates": dates, "cutoff_price": cutoff_price,
        "cutoff_date": cutoff_date, "n": n,
    }


def _compute_metrics(pred, actual, upper, lower, cutoff_price):
    """Calculate all accuracy metrics from predicted vs actual arrays."""
    n = len(pred)
    errors = np.abs(pred - actual)
    pct_errors = errors / np.where(actual != 0, actual, 1) * 100

    mae = float(np.mean(errors))
    mape = float(np.mean(pct_errors))
    rmse = float(np.sqrt(np.mean((pred - actual) ** 2)))
    max_error = float(np.max(errors))
    max_error_pct = float(np.max(pct_errors))

    step = 5
    if n > step * 2:
        actual_5d = actual[step:] - actual[:-step]
        pred_5d = pred[step:] - pred[:-step]
        actual_dir = np.sign(actual_5d)
        pred_dir = np.sign(pred_5d)
        valid = actual_dir != 0
        if np.sum(valid) > 0:
            direction_accuracy = float(np.sum(pred_dir[valid] == actual_dir[valid]) / np.sum(valid) * 100)
        else:
            direction_accuracy = 50.0
    else:
        direction_accuracy = 50.0

    hits = np.sum((actual >= lower) & (actual <= upper))
    hit_rate = float(hits / n * 100)

    end_pred = float(pred[-1])
    end_actual = float(actual[-1])
    pred_direction = "up" if end_pred > cutoff_price else "down"
    actual_direction = "up" if end_actual > cutoff_price else "down"
    overall_direction_correct = pred_direction == actual_direction

    return {
        "mae": mae, "mape": mape, "rmse": rmse,
        "direction_accuracy": direction_accuracy, "hit_rate": hit_rate,
        "max_error": max_error, "max_error_pct": max_error_pct,
        "overall_direction_correct": overall_direction_correct,
        "end_predicted": end_pred, "end_actual": end_actual,
    }


def backtest_prediction(history_df: pd.DataFrame, window: str = "3mo", ticker: str = "") -> dict | None:
    """
    Walk-forward backtest: run multiple sub-period backtests and average metrics.
    For 3mo window, runs 3 consecutive 1-month backtests across different market conditions.
    """
    if history_df is None or history_df.empty:
        return None

    test_days = BACKTEST_WINDOWS.get(window, 90)
    if len(history_df) < test_days + 504:
        return None

    cache_key = f"bt2_{ticker}_{window}_{history_df.index[-1]}"
    if cache_key in _backtest_cache:
        return _backtest_cache[cache_key]

    n_folds = 3
    fold_size = test_days // n_folds
    if fold_size < 15:
        fold_size = test_days
        n_folds = 1

    all_pred = []
    all_actual = []
    all_upper = []
    all_lower = []
    all_dates = []
    first_cutoff_date = None
    first_cutoff_price = None
    folds_run = 0

    for fold in range(n_folds):
        offset = test_days - (fold + 1) * fold_size
        if offset < 0:
            offset = 0
        end_idx = len(history_df) - offset
        fold_history = history_df.iloc[:end_idx].copy()

        bt = _run_single_backtest(fold_history, fold_size)
        if bt is None:
            continue

        all_pred.append(bt["pred"])
        all_actual.append(bt["actual"])
        all_upper.append(bt["upper"])
        all_lower.append(bt["lower"])
        all_dates.extend(bt["dates"])
        folds_run += 1

        if first_cutoff_date is None:
            first_cutoff_date = bt["cutoff_date"]
            first_cutoff_price = bt["cutoff_price"]

    if folds_run == 0:
        return None

    pred = np.concatenate(all_pred)
    actual = np.concatenate(all_actual)
    upper = np.concatenate(all_upper)
    lower = np.concatenate(all_lower)
    cutoff_price = first_cutoff_price

    m = _compute_metrics(pred, actual, upper, lower, cutoff_price)

    n = len(pred)
    idx = _make_index(n, 150)
    series = []
    for i in idx:
        series.append({
            "time": all_dates[i],
            "predicted": round(float(pred[i]), 2),
            "actual": round(float(actual[i]), 2),
            "upper": round(float(upper[i]), 2),
            "lower": round(float(lower[i]), 2),
        })

    result = {
        "ticker": ticker,
        "window": window,
        "test_days": n,
        "n_folds": folds_run,
        "cutoff_date": first_cutoff_date.strftime("%Y-%m-%d"),
        "cutoff_price": round(cutoff_price, 2),
        "end_predicted": round(m["end_predicted"], 2),
        "end_actual": round(m["end_actual"], 2),
        "overall_direction_correct": m["overall_direction_correct"],
        "metrics": {
            "mae": round(m["mae"], 2),
            "mape": round(m["mape"], 2),
            "rmse": round(m["rmse"], 2),
            "direction_accuracy": round(m["direction_accuracy"], 1),
            "hit_rate": round(m["hit_rate"], 1),
            "max_error": round(m["max_error"], 2),
            "max_error_pct": round(m["max_error_pct"], 2),
        },
        "series": series,
    }
    _backtest_cache[cache_key] = result
    return result
