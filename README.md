# StockVision Pro

A smart stock watching and investment recommendation app that uses AI to predict stock prices, analyze market trends, and help you build optimized portfolios.

---

## What Does This App Do?

StockVision Pro helps you make smarter investment decisions by:

1. **Watching Stocks** — View live prices, charts, company info, and news for any S&P 500 stock or ETF.
2. **Predicting Prices** — An ensemble AI model (Prophet + Gradient Boosting + Monte Carlo) forecasts where a stock's price might go over the next 1 month to 5 years.
3. **Telling You When to Buy/Sell** — The AI analyzes technical indicators and tells you the best time to enter or exit.
4. **Recommending Investments** — Based on your account type (Individual, Roth IRA, 401k, etc.), the app recommends stocks and ETFs tailored to your strategy.
5. **Building Portfolios** — Enter how much money you want to invest, and the AI allocates it across the best stocks and ETFs for you.
6. **Testing Model Accuracy** — A dedicated tab lets you backtest the AI model against historical data to see how accurate its predictions really are.

---

## How It Works (Simple Explanation)

```
You (Browser)  →  Frontend (Vue.js)  →  Backend (FastAPI/Python)  →  Yahoo Finance + AI Models
```

- **You** open `http://localhost:3000` in your browser.
- The **frontend** (built with Vue.js) shows you a beautiful dashboard.
- It talks to the **backend** (built with Python/FastAPI) running on port 8000.
- The backend fetches real stock data from **Yahoo Finance** and runs **AI predictions** using an ensemble of Prophet, Gradient Boosting, and Monte Carlo models.

---

## Features

### Dashboard Tab
- **Price Chart** — Interactive candlestick chart showing historical prices and volume.
- **AI Forecast** — Prediction graph showing where the price might go (1 month to 5 years ahead), with a confidence band showing the range of possible outcomes.
- **Background Preloading** — When you open a stock, the selected horizon loads first, then all other horizons (1M, 3M, 6M, 1Y, 2Y, 5Y) preload silently in the background. Switching horizons is instant once preloaded (indicated by a green dot on the button).
- **AI Signal** — A clear recommendation: STRONG BUY, BUY, HOLD, SELL, or STRONG SELL.
- **Buy/Sell Timing** — The best dates and prices to buy and sell based on the prediction.
- **Invest Today** — How much to invest right now, with expected returns for different budget levels ($100, $500, $1000, etc.).
- **Company Info** — Sector, industry, description, and key officers.
- **Key Metrics** — P/E ratio, market cap, dividend yield, EPS, and more.
- **Financial Snapshot** — Valuation, profitability, and dividend data.
- **Latest News** — Recent headlines about the company.
- **Technical Analysis** — RSI, MACD, Bollinger Bands, Stochastic, moving averages, and more.

### Smart Invest Tab
- Enter any dollar amount (e.g., $500).
- Choose how many positions you want (or let AI decide).
- The AI builds an optimized portfolio, splitting your money across the best stocks and ETFs.
- Click any allocation tile to see full details about that stock.
- A "Back to Smart Invest" button lets you return without losing your portfolio.

### Model Test Tab
- **Walk-Forward Backtesting** — Tests the AI model against real historical data using multiple consecutive test windows (not just one).
- **Metrics Displayed** — MAPE (Mean Absolute Percentage Error), Hit Rate (how often the actual price falls within the predicted confidence band), 5-Day Direction Accuracy (does the model predict the right direction of movement?), and Max Error.
- **Visual Chart** — Overlays the predicted price line, actual price line, and confidence band so you can visually assess accuracy.
- **Beginner Explanations** — Each metric card has a plain-English explanation of what the number means and whether it's good or bad.
- **Search Autocomplete** — Type any ticker to test its prediction accuracy with live suggestions.

### Crypto Tab
- **Live Market Data** — Top 50 cryptocurrencies by market cap, fetched dynamically from CoinGecko's free API (refreshes every 5 minutes).
- **Top Cards** — The top 4 coins (BTC, ETH, etc.) displayed as highlight cards with sparkline mini-charts and 24h price change.
- **Gainers / Losers / Market Cap** — Three collapsible sections showing the top 10 gainers, losers, and largest cryptos.
- **Full Coin Table** — A sortable table of all 50 coins with rank, price, 24h change, market cap, and volume.
- **Crypto Search** — Type any crypto name or symbol to find it with autocomplete suggestions.
- **Dashboard Integration** — Click any coin to view its full dashboard with price charts, AI predictions, and buy/sell signals. A "Back to Crypto" button lets you return.
- **Global Search** — Cryptos also appear in the main NavBar search (e.g., typing "BTC" suggests "Bitcoin (Crypto)").
- **Beginner Tip** — An info card at the bottom explains what crypto is and the risks involved.

### Sidebar
- **Account Info** — Shows your selected account type with strategy tips.
- **AI Picks** — Dynamically recommended stocks and ETFs based on market conditions and account type.
- **Top ETFs** — Best-performing ETFs today.
- **Top Gainers / Losers** — Stocks with the biggest daily moves.
- **Market Cap Leaders** — Largest companies by market cap.
- All sections are collapsible with item counts.

### Navigation
- **Market Banner** — Scrolling ticker showing S&P 500, NASDAQ, DOW, Bitcoin, Gold, Oil, and more.
- **Search Bar** — Type any ticker or company name to get live autocomplete suggestions.
- **Account Selector** — Switch between Individual, Roth IRA, Traditional IRA, 401(k), and HSA. Recommendations and allocations adapt to the selected account type.

---

## Tech Stack

| Layer | Technology | What It Does |
|-------|-----------|--------------|
| **Frontend** | Vue.js 3 + Vite | The user interface you see in the browser |
| **Styling** | Tailwind CSS 4 | Makes everything look clean and modern |
| **Charts** | Lightweight Charts (TradingView) | Candlestick price charts |
| **Charts** | Chart.js + vue-chartjs | AI prediction and backtest charts |
| **HTTP Client** | Axios | Sends requests from frontend to backend |
| **Backend** | FastAPI (Python) | Handles API requests and business logic |
| **Server** | Uvicorn | Runs the FastAPI backend |
| **Stock Data** | yfinance | Fetches real-time stock data from Yahoo Finance |
| **AI Model** | Prophet (by Meta/Facebook) | Time-series forecasting — captures trends and seasonality |
| **AI Model** | GradientBoostingRegressor (scikit-learn) | Short-term momentum/mean-reversion predictions using technical features |
| **Simulation** | Monte Carlo (GBM) | Adds realistic volatility and confidence intervals |
| **Data** | pandas + numpy | Data processing and calculations |
| **Caching** | cachetools (TTLCache) | Stores results temporarily so repeated requests are instant |
| **HTML Parsing** | lxml | Scrapes S&P 500 company list from Wikipedia |
| **Crypto Data** | CoinGecko API (free) | Fetches top 50 cryptos by market cap with live prices |

---

## Project Structure

```
stock dasboard/
├── backend/                    # Python backend (FastAPI)
│   ├── main.py                 # API endpoints (stock, predict, recommend, allocate, backtest, etc.)
│   ├── data_fetcher.py         # Fetches stock data, company info, news from Yahoo Finance
│   ├── predictor.py            # AI prediction engine (Prophet + GBR + Monte Carlo ensemble)
│   ├── screener.py             # Market scanner (S&P 500, ETFs, recommendations, allocations)
│   └── requirements.txt        # Python dependencies
│
├── frontend/                   # Vue.js frontend
│   ├── index.html              # HTML entry point
│   ├── package.json            # JavaScript dependencies
│   ├── vite.config.js          # Vite dev server config (proxy to backend)
│   └── src/
│       ├── App.vue             # Main app layout (tabs, sidebar, dashboard, prediction caching)
│       ├── api.js              # API client (talks to backend)
│       ├── main.js             # Vue app bootstrap
│       ├── style.css           # Global styles + Tailwind
│       └── components/
│           ├── TopBanner.vue       # Scrolling market ticker
│           ├── NavBar.vue          # Search bar, account selector, sidebar toggle
│           ├── SidePanel.vue       # Collapsible sidebar with recommendations
│           ├── StockChart.vue      # Candlestick + volume chart
│           ├── PredictionChart.vue # AI forecast line chart with preload indicators
│           ├── SignalCard.vue      # AI signal, buy/sell timing, invest today guide
│           ├── MetricsGrid.vue     # Key financial metrics
│           ├── CompanyInfo.vue     # Company details and officers
│           ├── NewsPanel.vue       # Latest news headlines
│           ├── FinancialSnapshot.vue # Financial data tables
│           ├── SmartInvest.vue     # Portfolio builder tool
│           ├── ModelAccuracy.vue   # Model backtesting and accuracy metrics
│           └── CryptoTab.vue      # Cryptocurrency markets browser
│
└── README.md                   # This file
```

---

## How to Run

### Prerequisites
- **Python 3.10+** installed
- **Node.js 18+** installed
- **pip** (Python package manager)
- **npm** (Node package manager)

### Step 1: Install Backend Dependencies

```bash
cd "stock dasboard/backend"
pip install -r requirements.txt
```

### Step 2: Start the Backend

```bash
cd "stock dasboard/backend"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The backend will start at `http://localhost:8000`.

### Step 3: Install Frontend Dependencies

```bash
cd "stock dasboard/frontend"
npm install
```

### Step 4: Start the Frontend

```bash
cd "stock dasboard/frontend"
npm run dev
```

The frontend will start at `http://localhost:3000`.

### Step 5: Open in Browser

Go to **http://localhost:3000** — you should see the StockVision Pro dashboard.

---

## API Endpoints

| Endpoint | What It Does |
|----------|--------------|
| `GET /api/stock/{ticker}` | Get price, history, metrics, financials, news for a stock |
| `GET /api/predict/{ticker}?horizon=1yr` | Get AI price prediction (1mo, 3mo, 6mo, 1yr, 2yr, 5yr) |
| `GET /api/backtest/{ticker}?window=90` | Run walk-forward backtest and return accuracy metrics |
| `GET /api/top-performers` | Get today's top gainers, losers, and market cap leaders |
| `GET /api/top-etfs` | Get ETF performance rankings |
| `GET /api/recommendations?account=individual` | Get AI-recommended stocks/ETFs for an account type |
| `GET /api/allocate?amount=500&account=individual&positions=0` | Build a portfolio allocation |
| `GET /api/market-banner` | Get market index data for the scrolling banner |
| `GET /api/suggest?q=app` | Get search autocomplete suggestions (stocks, ETFs, and crypto) |
| `GET /api/search?q=AAPL` | Validate and look up a ticker |
| `GET /api/crypto-markets` | Get top 50 cryptos with gainers, losers, and market cap leaders |
| `GET /api/crypto-suggest?q=bit` | Get crypto-specific search suggestions |

---

## How the AI Works

### Ensemble Prediction Model

The AI uses three models working together, each contributing what it does best:

1. **Prophet Model** (trend & seasonality) — Meta's time-series model learns from up to 10 years of historical prices. It captures long-term trends, weekly patterns, monthly cycles, and quarterly seasonality. It is the primary model, especially for longer horizons (2–5 years).

2. **Gradient Boosting Regressor** (short-term momentum) — A scikit-learn machine learning model trained on technical features like log returns, high/low percentages, volume changes, and price ranges. It predicts 5-day forward returns and chains them together to build a price path. It is strongest for short-term forecasts (1–6 months) and is automatically skipped for horizons beyond 2 years to avoid compounding errors.

3. **Monte Carlo Simulation** (volatility & confidence) — 300 random price paths are generated using Geometric Brownian Motion with the stock's real historical volatility. This adds realistic "bumpiness" and produces upper/lower confidence bounds.

### How They Blend

- For **short horizons** (up to 1 year): Prophet 50% + GBR 50%, with Monte Carlo providing the confidence band.
- For **2-year horizons**: Prophet 75% + GBR 25% — GBR's influence is reduced because chained 5-day predictions compound errors.
- For **5-year horizons**: Prophet 90% + Monte Carlo only — GBR is skipped entirely.

The Monte Carlo paths are blended into the final prediction to add realistic volatility. The confidence band uses the 5th and 95th percentiles of the Monte Carlo-adjusted paths, capped to prevent exponential divergence on long horizons (upper bound capped at ~2x of predicted price, lower bound floored at ~10% of predicted price).

### Background Preloading

When you view a stock's prediction for any horizon, the frontend automatically preloads all other horizons (1M, 3M, 6M, 1Y, 2Y, 5Y) in the background. This means:
- The first horizon you select loads normally (may take a few seconds).
- All other horizons load silently while you're viewing the chart.
- Switching to a preloaded horizon is **instant** — no loading spinner.
- A small green dot appears on horizon buttons that are already cached.
- If you switch to a different stock, the old preloading stops and fresh preloading begins.

### Walk-Forward Backtesting

The Model Test tab uses **walk-forward validation** to honestly assess prediction accuracy:

1. The historical data is divided into multiple consecutive test windows (e.g., three 1-month windows for a 3-month backtest).
2. For each window, the model is trained on all data before that window and then predicts forward.
3. Predictions from all windows are stitched together.
4. Metrics are computed across the combined results, giving a more realistic accuracy assessment than a single train/test split.

### Buy/Sell Signals
The AI analyzes 8 technical indicators:
- **RSI** (Relative Strength Index) — Is the stock overbought or oversold?
- **MACD** — Is momentum shifting up or down?
- **Bollinger Bands** — Is the price at the top or bottom of its range?
- **Stochastic Oscillator** — Another overbought/oversold measure.
- **Moving Averages** (20, 50, 200 day) — Is the price above or below key levels?
- **Volume** — Is trading activity unusual?
- **Momentum** (5-day and 20-day returns) — Which direction is the stock trending?
- **Volatility** (20-day) — How much is the price swinging?

Each indicator votes bullish or bearish, and the combined score determines the recommendation.

### Smart Allocation
1. Based on your **account type**, the AI applies a strategy (growth, income, aggressive growth, or steady growth).
2. It scans the top S&P 500 stocks and 300+ dynamically discovered ETFs.
3. Each is scored using fast momentum-based signals (not full model training, for speed).
4. Your money is split across the top-scoring picks, weighted by their scores.
5. The number of positions scales with your investment amount (more money = more diversification).

---

## Account Types Explained

| Account | Strategy | Best For |
|---------|----------|----------|
| **Individual** | Growth | General investing. Favors tax-efficient ETFs. |
| **Roth IRA** | Aggressive Growth | Tax-free gains. Best for high-growth tech stocks. |
| **Traditional IRA** | Income | Tax-deferred. Great for dividend stocks and bonds. |
| **401(k)** | Steady Growth | Long-term retirement. Simple index funds. |
| **HSA** | Aggressive Growth | Triple tax advantage. Invest aggressively for decades. |

---

## Data Sources

- **Stock Prices & Company Info** — Yahoo Finance (via `yfinance` library)
- **S&P 500 Company List** — Scraped dynamically from Wikipedia (updates every 24 hours)
- **ETF List** — Discovered dynamically using Yahoo Finance Lookup (300+ ETFs, refreshed daily)
- **Cryptocurrency Data** — CoinGecko free API (top 50 by market cap, refreshed every 30 minutes)
- **Crypto Price History** — Yahoo Finance (via `yfinance` with `-USD` suffix tickers like `BTC-USD`)
- **Market Indices** — S&P 500, NASDAQ, DOW 30, Russell 2000, VIX, Gold, Crude Oil, Bitcoin

---

## Caching

To keep the app fast, data is cached at different intervals:

| Data | Cache Duration | Why |
|------|---------------|-----|
| S&P 500 list | 24 hours | Company list rarely changes |
| ETF discovery | 24 hours | ETF universe is stable day-to-day |
| ETF names | 24 hours | Names don't change |
| Stock info | 10 minutes | Prices update during market hours |
| Top performers | 10 minutes | Rankings shift throughout the day |
| Recommendations | 30 minutes | AI scores don't change rapidly |
| Market banner | 5 minutes | Index prices update frequently |
| Predictions | 1 hour | Forecasts are computationally expensive |
| Backtests | 1 hour | Historical accuracy doesn't change rapidly |
| Crypto markets | 30 minutes | Crypto prices are volatile but the top 50 list is fairly stable |
| Frontend prediction cache | Per session | Predictions are cached in-browser for instant horizon switching |

---

## Performance Optimizations

- **Background preloading** — All prediction horizons preload after the first one renders, so switching is instant.
- **Confidence band capping** — Long-horizon Monte Carlo bands are capped to prevent exponential divergence that would make charts unreadable.
- **Fast recommendation scanning** — Recommendations use momentum-based scoring (not full model training) so they load in seconds, not minutes.
- **GBR skipped for long horizons** — The Gradient Boosting model is only used for horizons up to 2 years, avoiding compounded prediction errors.
- **Prophet training data capped** — Prophet trains on a max of 10 years of data for speed, even if more history is available.
- **Async endpoints** — All backend API calls run in a thread pool so one slow request doesn't block others.

---

## Important Notes

- This app is for **educational purposes only**. It is not financial advice.
- AI predictions are based on historical patterns and technical analysis — the future is never guaranteed.
- Always do your own research before making investment decisions.
- The app works best during US market hours (9:30 AM – 4:00 PM ET) when live data is flowing.
- First load may take a few seconds as the AI models train. Subsequent loads use cached results.
