# Free & Low-Cost APIs for Deep US Stock Market Analysis (Python Bot)

## Yahoo Finance Endpoints Beyond the Screener API

### Takeaway
Yahoo Finance exposes multiple unofficial but widely-used REST endpoints accessible via Python `requests` or the `yfinance` wrapper — covering OHLCV history, earnings calendars, analyst ratings, market summary, and quoteSummary modules — all for free with no API key, though a valid User-Agent header is required to avoid 429 throttling.

### Cited Findings
- The chart endpoint `https://query2.finance.yahoo.com/v8/finance/chart/{symbol}` returns a JSON payload with timestamps, OHLCV arrays under `indicators.quote[0]`, meta fields (timezone, exchange, currency, 52-week range), and dividends/splits — [Source](https://scrapfly.io/blog/posts/guide-to-yahoo-finance-api)
- Required request pattern: `GET` with params `range` (5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max) and `interval` (1m, 5m, 15m, 30m, 60m, 1d, 1wk, 1mo), plus a browser-style `User-Agent` header; HTTP 429 means rate-limited — [Source](https://scrapfly.io/blog/posts/guide-to-yahoo-finance-api)
- The quoteSummary endpoint `https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}?modules={module}` accepts comma-separated modules: `earningsHistory`, `earningsCalendar`, `earningsTrend`, `financialData`, `defaultKeyStatistics`, `recommendationTrend`, `upgradeDowngradeHistory`, `calendarEvents` — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- `yfinance` library (PyPI: `yfinance`) wraps these endpoints; key Ticker attributes: `.history()` (OHLCV), `.info` (52-week high/low, analyst target, sector, beta), `.earnings_dates` (upcoming and past earnings dates), `.recommendations` (analyst buy/sell/hold history), `.analyst_price_targets` (consensus target), `.earnings` (annual/quarterly EPS) — [Source](https://pypi.org/project/yfinance/)
- Market summary (all sectors, indices) accessible at `https://finance.yahoo.com/markets/` scrape or via `yf.download()` for sector ETF tickers in bulk — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- Yahoo Finance Alexandria provider `finance-yahoo-com/equities/earnings` returns: next earnings date, consensus EPS/revenue estimates for the upcoming quarter, last four quarters of EPS actuals vs estimates with surprise percentages, and analyst estimate trend by period (0q, +1q, 0y, +1y) — [Source (Alexandria tool catalog)](https://query2.finance.yahoo.com)

### Inferences
- The `/v10/finance/quoteSummary/` endpoint with the `recommendationTrend` and `upgradeDowngradeHistory` modules is the most direct free source for analyst signals without any API key
- Combining `.info['52WeekHigh']` / `.info['52WeekLow']` with `.history(period='1y')` from yfinance gives all data needed for relative strength ranking

### Gaps
- Official rate limits on Yahoo Finance endpoints are undocumented; community guidance suggests ~2000 requests/hour before throttling, but this is unconfirmed
- The `/v8/finance/chart/` endpoint's availability for real-time intraday data beyond 15-minute delay is uncertain for free use


## Yahoo Finance `/v8/finance/chart/` Response Structure for Technical Indicators

### Takeaway
The `/v8/finance/chart/` endpoint returns raw OHLCV time-series data sufficient to compute all standard technical indicators (RSI, MACD, Bollinger Bands, moving averages) in Python using pandas — it does not compute indicators server-side, so all calculation is local.

### Cited Findings
- Response structure: `chart.result[0]` contains `meta` (symbol, currency, timezone, regularMarketPrice, 52wk range), `timestamp` (array of Unix timestamps), and `indicators.quote[0]` (arrays of open, high, low, close, volume) — [Source](https://scrapfly.io/blog/posts/guide-to-yahoo-finance-api)
- Example parsing: `closes = result["indicators"]["quote"][0]["close"]` and `timestamps = result["timestamp"]` — convert with `datetime.fromtimestamp(ts, tz)` — [Source](https://scrapfly.io/blog/posts/guide-to-yahoo-finance-api)
- For daily data (`interval=1d`), the endpoint returns split-adjusted and dividend-adjusted closes going back decades; for intraday (1m, 5m), Yahoo only retains 30 days (1m) or 60 days (5m/15m/30m) — [Alexandria tool description: finance-yahoo-com/equities/history]
- `adj_close` (dividend-adjusted) is included in daily and longer-interval bars, enabling accurate return calculations across dividend events — [Alexandria tool description: finance-yahoo-com/equities/history]

### Inferences
- Requesting `interval=1d&range=2y` provides ~504 daily bars — enough for 200-day MA, RSI(14), MACD(12,26,9), and 52-week relative strength
- Since Yahoo does not apply technical indicator computation server-side, the full OHLCV array must be downloaded and processed locally with pandas/numpy or TA-Lib


## Sector ETF Performance for Free Sector Rotation Detection

### Takeaway
All 11 SPDR sector ETFs (XLK, XLF, XLE, etc.) can be fetched freely via `yf.download()` or the Yahoo Finance chart endpoint, enabling daily sector rotation scoring by comparing 1-week, 1-month, and 3-month performance across sectors.

### Cited Findings
- The 11 SPDR sector ETFs covering US equities: XLK (Technology), XLF (Financials), XLE (Energy), XLV (Health Care), XLI (Industrials), XLU (Utilities), XLY (Consumer Discretionary), XLP (Consumer Staples), XLRE (Real Estate), XLB (Materials), XLC (Communication Services) — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- Batch download: `yf.download(["XLK","XLF","XLE","XLV","XLI","XLU","XLY","XLP","XLRE","XLB","XLC"], period="6mo", interval="1d")` returns a MultiIndex DataFrame with OHLCV for all tickers in one call — [Source](https://www.interactivebrokers.com/campus/ibkr-quant-news/yfinance-library-a-complete-guide/)
- Performance computation: `returns = (df['Close'].iloc[-1] / df['Close'].iloc[-N]) - 1` where N=5 (1W), 21 (1M), 63 (3M), 126 (6M) gives relative sector performance — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- Sector breadth (% of stocks in a sector above 50-day MA) can be computed by downloading all S&P 500 constituents in a sector from a free screener source, but requires fetching multiple tickers (~500 requests) — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- Relative rotation graphs (RRG) framework: plot each sector ETF by its JdK RS-Ratio (rolling 52-week relative strength vs SPY) and JdK RS-Momentum (rate of change of RS-Ratio) to classify sectors as Leading, Weakening, Lagging, or Improving — [Source](https://medium.com)

### Inferences
- Fetching 11 sector ETFs + SPY + ^VIX + ^TNX (10Y yield) in one `yf.download()` call covers sector rotation, benchmark comparison, and macro context in a single API call per daily run
- Sector ETF performance rankings over multiple windows (1W, 1M, 3M) is a robust free-tier proxy for institutional sector rotation without needing premium data


## FRED API: Free Macroeconomic Indicators

### Takeaway
The Federal Reserve Bank of St. Louis FRED API provides free access to 800,000+ macroeconomic series including Fed funds rate, yield curve, VIX, CPI, GDP, and unemployment — accessible via Python `requests` with a free API key (no credit card, instant registration).

### Cited Findings
- FRED API base URL: `https://api.stlouisfed.org/fred/series/observations?series_id={ID}&api_key={KEY}&file_type=json` — requires a free API key obtained at fred.stlouisfed.org/docs/api/api_key.html — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- Core API endpoints: `fred/series/observations` (get time-series data values), `fred/series/search` (find series by keyword), `fred/series` (get series metadata), `fred/releases` (economic release calendar) — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- Key macro series IDs for market regime: 
  - `FEDFUNDS` — Federal Funds Effective Rate (monthly)
  - `DGS2` — 2-Year Treasury Constant Maturity Rate (daily)
  - `DGS10` — 10-Year Treasury Constant Maturity Rate (daily)
  - `DGS30` — 30-Year Treasury Constant Maturity Rate (daily)
  - `T10Y2Y` — 10-Year minus 2-Year Treasury Spread (yield curve, daily)
  - `VIXCLS` — CBOE Volatility Index: VIX (daily)
  - `CPIAUCSL` — CPI for All Urban Consumers (monthly, NSA index level)
  - `UNRATE` — Unemployment Rate (monthly)
  - `PAYEMS` — Nonfarm Payrolls (monthly)
  - `GDP` / `GDPC1` — Nominal / Real GDP (quarterly)
  - `BAMLH0A0HYM2` — ICE BofA US High Yield Option-Adjusted Spread (daily, credit spread proxy)
  — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- FRED V2 API allows bulk retrieval of all observations for all series in a release simultaneously — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- `units` parameter transforms data server-side: `lin` (levels), `pc1` (year-over-year % change), `pch` (period % change) — avoiding local recalculation — [Source: Alexandria tool description for fred/series/observations]
- `frequency` parameter aggregates to lower frequencies: `d` (daily), `w` (weekly), `m` (monthly), `q` (quarterly) — [Source: Alexandria tool description for fred/series/observations]

### Inferences
- A single daily FRED API call for `T10Y2Y` (yield curve inversion) + `VIXCLS` (volatility) + `BAMLH0A0HYM2` (credit spread) gives three market regime signals with no paid subscription
- VIX is available directly from FRED as `VIXCLS` (daily) so no Yahoo Finance scraping is required for VIX in macro context

### Gaps
- FRED series `VIXCLS` has a 1-business-day lag (released next trading day); for real-time VIX, Yahoo Finance `^VIX` via yfinance is needed
- FRED API rate limits: community documentation suggests 1000 requests/day on a free key, but official documentation does not specify this clearly


## Computing RSI, MACD, and 52-Week Relative Strength in Python

### Takeaway
RSI, MACD, and 52-week relative strength are all computable from raw OHLCV data using pandas alone (no TA-Lib dependency), with well-established formulas available in open-source Python code.

### Cited Findings
- **RSI (14-period)** using pandas rolling mean (SMA-smoothed, not Wilder-smoothed):
  ```python
  def calculate_rsi(close, window=14):
      delta = close.diff()
      gain = delta.where(delta > 0, 0).rolling(window=window).mean()
      loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
      rs = gain / loss
      return 100 - (100 / (1 + rs))
  ```
  — [Source](https://www.interactivebrokers.com/campus/ibkr-quant-news/implementing-technical-indicators-in-python-for-trading/)
- **MACD (12,26,9)** using EWM (exponential weighted moving average):
  ```python
  def calculate_macd(close):
      ema12 = close.ewm(span=12, adjust=False).mean()
      ema26 = close.ewm(span=26, adjust=False).mean()
      macd_line = ema12 - ema26
      signal_line = macd_line.ewm(span=9, adjust=False).mean()
      histogram = macd_line - signal_line
      return macd_line, signal_line, histogram
  ```
  — [Source](https://www.interactivebrokers.com/campus/ibkr-quant-news/implementing-technical-indicators-in-python-for-trading/)
- **52-week relative strength** (stock performance vs benchmark):
  ```python
  def rs_52w(stock_close, benchmark_close):
      stock_return = stock_close.iloc[-1] / stock_close.iloc[-252] - 1
      bench_return = benchmark_close.iloc[-1] / benchmark_close.iloc[-252] - 1
      return stock_return / bench_return  # RS ratio > 1 = outperforming
  ```
  — [Source](https://www.pyquantnews.com/free-python-resources/python-for-trading-key-technical-indicators)
- RSI overbought threshold: >70; oversold: <30; standard window is 14 periods — [Source](https://www.interactivebrokers.com/campus/ibkr-quant-news/implementing-technical-indicators-in-python-for-trading/)
- For more accurate Wilder's RSI (as used by most charting platforms), replace `rolling().mean()` with `ewm(alpha=1/window, adjust=False).mean()` — [Source](https://medium.com/@rbdundas)
- `ta-lib` Python package wraps the C TA-Lib library for 150+ indicators but requires system-level compilation; pure-Python alternatives: `pandas-ta` and `ta` packages on PyPI provide RSI, MACD, Bollinger Bands, ATR, Stochastic without system dependencies — [Source](https://pypi.org/project/pandas-ta/)

### Inferences
- For an automated daily bot, `pandas-ta` or `ta` are preferable to `ta-lib` as they install via pip without C library dependencies and cover all needed indicators
- Computing RSI and MACD on sector ETF closes provides sector-level momentum signals comparable to per-stock analysis


## FRED API for Market Regime Detection (VIX, Yield Curve, Macro)

### Takeaway
FRED provides the yield curve spread (T10Y2Y), high-yield credit spread (BAMLH0A0HYM2), and VIX (VIXCLS) as daily series — the three most common free-tier inputs for a rules-based market regime classifier.

### Cited Findings
- FRED series `T10Y2Y` (10Y minus 2Y Treasury spread) goes negative during yield curve inversions historically preceding recessions; daily frequency, available from FRED with 1-day lag — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- ICE BofA US High Yield Spread (`BAMLH0A0HYM2`): credit spread above 400bps historically correlates with risk-off; below 300bps with risk-on regimes — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- FRED API Python call example:
  ```python
  import requests
  def get_fred_series(series_id, api_key, start_date="2020-01-01"):
      url = "https://api.stlouisfed.org/fred/series/observations"
      params = {
          "series_id": series_id,
          "api_key": api_key,
          "file_type": "json",
          "observation_start": start_date,
          "sort_order": "desc",
          "limit": 10
      }
      r = requests.get(url, params=params)
      return r.json()["observations"]
  ```
  — [Source](https://fred.stlouisfed.org/docs/api/fred/)
- VIX levels for regime classification: VIX < 15 → low volatility / risk-on; VIX 15–20 → neutral; VIX 20–30 → elevated / caution; VIX > 30 → fear / risk-off — [Source](https://medium.com/@alexzap922/spy-vix-market-regime-detection-and-risk-aware-trading-with-deeptime-63a8cf66bd83)

### Inferences
- Combining `T10Y2Y` (yield curve), `BAMLH0A0HYM2` (credit spread), and `^VIX` (from Yahoo Finance for real-time) gives three orthogonal regime signals; requiring 2 of 3 "risk-off" signals avoids false positives
- FRED API key registration takes 2–3 minutes at fred.stlouisfed.org and is completely free, with no commercial restrictions for research/analysis use


## Market Regime Detection: Risk-On vs Risk-Off

### Takeaway
A simple, battle-tested rules-based regime classifier uses three lenses — trend (SPY vs 200-day MA), volatility (VIX level), and credit (HY spread) — to assign Risk-On / Caution / Risk-Off states daily using only free data from Yahoo Finance and FRED.

### Cited Findings
- Published framework (backtested January 2025 – July 2026) using three lenses: (1) SPY above/below 200-day MA for trend, (2) VIX level for volatility, (3) credit conditions; all three favorable = Risk-On (100% equity), two or more unfavorable = Risk-Off (0% equity), one unfavorable = Caution — [Source](https://fabiobaruffa.com/articles/market-regime-framework/)
- The model caught the Spring 2025 correction (cascaded from Risk-On to Risk-Off), cutting equity exposure through the worst of the April decline — [Source](https://fabiobaruffa.com/articles/market-regime-framework/)
- Research approach using Hidden Markov Models (HMM) or clustering on SPY daily returns + VIX levels + rolling realized volatility to discover latent market regimes — [Source](https://medium.com/@alexzap922/spy-vix-market-regime-detection-and-risk-aware-trading-with-deeptime-63a8cf66bd83)
- Hybrid ML approach using SPY, IWM (small-cap), HYG (high yield), LQD (investment grade), and VIX for regime detection — ratio of HYG to LQD (risk asset vs safe asset) is a key signal — [Source](https://wire.insiderfinance.io/hybrid-machine-learning-for-market-regime-detection-part-1-spy-iwm-hyg-lqd-volatility-vix-d61a9d3fd96d)
- Python regime implementation (simple rules):
  ```python
  import yfinance as yf
  import pandas as pd

  def get_market_regime():
      tickers = yf.download(["SPY", "^VIX", "HYG", "LQD"], period="1y", interval="1d", auto_adjust=True)
      closes = tickers["Close"]
      
      # Trend: SPY vs 200-day MA
      spy_ma200 = closes["SPY"].rolling(200).mean()
      trend_bullish = closes["SPY"].iloc[-1] > spy_ma200.iloc[-1]
      
      # Volatility: VIX level
      vix = closes["^VIX"].iloc[-1]
      vix_low = vix < 20
      
      # Credit: HYG/LQD ratio vs its 50-day MA
      credit_ratio = closes["HYG"] / closes["LQD"]
      credit_ma50 = credit_ratio.rolling(50).mean()
      credit_ok = credit_ratio.iloc[-1] > credit_ma50.iloc[-1]
      
      signals = [trend_bullish, vix_low, credit_ok]
      score = sum(signals)
      if score == 3:
          return "RISK_ON"
      elif score >= 2:
          return "CAUTION"
      else:
          return "RISK_OFF"
  ```
  — Synthesized from [Source](https://fabiobaruffa.com/articles/market-regime-framework/); [Source](https://wire.insiderfinance.io)

### Inferences
- Sector breadth (% of SPY constituents above their 50-day MA) is a more sensitive leading indicator of regime change than sector ETF levels alone, but requires fetching ~500 individual ticker histories daily — feasible but slow without caching
- HYG/LQD ratio is freely available via yfinance and is the most practical credit spread proxy without a FRED API key

### Gaps
- The optimal VIX threshold (15, 20, or 25) varies by backtesting period; the 20-level is a commonly cited threshold but lacks a single authoritative free-tier source for calibration


## Free Earnings Surprise and Analyst Estimate APIs

### Takeaway
Yahoo Finance's quoteSummary and yfinance's `.earnings_dates`, `.recommendations`, and `.analyst_price_targets` attributes provide free access to earnings surprise history, analyst consensus ratings, and price targets — without any API key.

### Cited Findings
- `yfinance` Ticker attributes for analyst/earnings data:
  - `.earnings_dates` — DataFrame of past and upcoming earnings dates with EPS estimates and actuals
  - `.recommendations` — DataFrame of analyst firm ratings (Buy/Sell/Hold/Outperform) with dates
  - `.analyst_price_targets` — dict with `mean`, `median`, `high`, `low` price targets
  - `.earnings_estimate` — quarterly and annual EPS estimate consensus
  - `.revenue_estimate` — quarterly and annual revenue estimate consensus
  - `.eps_revisions` — number of upward/downward EPS revisions (1Q, 2Q, 1Y, 2Y ahead)
  — [Source](https://pypi.org/project/yfinance/); [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- Yahoo Finance Alexandria provider `finance-yahoo-com/equities/earnings` returns: next earnings date, consensus EPS/revenue estimates for upcoming quarter, last four quarters of EPS actuals vs estimates with surprise %, and analyst estimate trend — [Source: Alexandria tool catalog]
- Earnings surprise computation: `surprise_pct = (actual_eps - estimated_eps) / abs(estimated_eps) * 100` — stocks with positive earnings surprise > 5% historically show short-term price momentum (Post-Earnings Announcement Drift) — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- Finviz.com (finviz.com/screener.ashx) provides analyst ratings, price targets, earnings data via HTML table scraping using `pandas.read_html()` or `requests` + BeautifulSoup — free without API key but subject to scraping detection — [Source](https://algotrading101.com/learn/yahoo-finance-api-guide/)
- OpenBB (open source, free, `pip install openbb`) provides a unified wrapper covering Yahoo Finance, FRED, and other free sources with a consistent Python API — [Source](https://github.com/OpenBB-finance/OpenBB)

### Inferences
- For a daily bot, `yfinance` `.earnings_dates` with `.earnings_estimate` and `.eps_revisions` provides the EPS surprise and estimate revision data needed for earnings-driven stock selection without any external API
- Finviz scraping is brittle (HTML structure changes, bot detection) and should be used only as a fallback; prefer yfinance for analyst data

### Gaps
- Number of analyst upgrades/downgrades within a rolling 30-day window is available through `.recommendations` but requires date-filtering in pandas; no source confirmed the lag between actual analyst action and Yahoo's data update
- Actual consensus EPS estimates from professional platforms (Bloomberg, FactSet, Refinitiv) are behind paywalls; Yahoo Finance estimates reflect a subset of analysts and may lag by 1–2 days after earnings announcements
