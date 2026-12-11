# Free & Low-Cost APIs for Deep Cryptocurrency Analysis

---

## Q1: What additional CoinGecko free API endpoints exist beyond basic market data?

### Takeaway
CoinGecko's free Demo plan provides 60+ endpoints and 10,000 monthly call credits at no cost, covering global market aggregates, trending coins, BTC dominance, total market cap, and a built-in Fear & Greed Index reading — all callable with a free API key registered at coingecko.com.

### Cited Findings
- The CoinGecko Demo plan is free to all users, with 10,000 monthly call credits that reset monthly and no cost. — [CoinGecko API Pricing](https://www.coingecko.com/en/api/pricing)
- Demo plan access uses the base URL `https://api.coingecko.com/api/v3/` with header `x-cg-demo-api-key: <key>`. — [CoinGecko Demo Reference Overview](https://docs.coingecko.com/demo/reference/endpoint-overview)
- `/api/v3/global` — returns `data.total_market_cap` (broken out by BTC, ETH, USD), `data.total_volume`, `data.market_cap_percentage` (BTC dominance as `data.market_cap_percentage.btc`), `data.market_cap_change_percentage_24h_usd`, `data.updated_at`, active_cryptocurrencies count, and markets count. BTC dominance sample value is ~57.95. — [CoinGecko Crypto Global Market Data](https://docs.coingecko.com/demo/reference/crypto-global)
- `/api/v3/global` also returns the current Crypto Fear & Greed Index on the free Demo plan, providing a built-in sentiment reading alongside market cap data. — [CoinGecko Best Free Crypto API guide](https://www.coingecko.com/learn/best-free-crypto-api)
- `/api/v3/search/trending` — returns 15 trending coins, 7 trending NFTs, and 6 trending categories in the last 24 hours on the Demo plan. Each coin item has fields: `id`, `coin_id`, `name`, `symbol`, `market_cap_rank`, `price_btc`, `score` (rank 0–14). — [CoinGecko Trending Search List](https://docs.coingecko.com/demo/reference/trending-search)
- `/api/v3/coins/markets` — returns per-coin OHLCV, market cap, volume, 24h change, circulating supply, and ATH for a given `vs_currency` and `ids` list. — [CoinGecko API](https://www.coingecko.com/en/api)
- `/api/v3/global/decentralized_finance_defi` — returns DeFi-specific data (DeFi market cap, top coin, defi-to-eth ratio); available on Demo plan. — [CoinGecko Docs](https://docs.coingecko.com/)
- `/api/v3/global/market_cap_chart` (historical time-series for total market cap) is **paid only** — available on Analyst, Lite, Pro, and Enterprise plans. — [CoinGecko Docs](https://docs.coingecko.com/reference/global-market-cap-chart)
- CoinGecko API covers 1,500+ exchanges, 21,000+ coins, and 860+ categories as of 2026. — [CoinGecko API Docs Homepage](https://docs.coingecko.com/)

### Inferences
- The `/global` endpoint is the single most valuable free call for regime analysis: one request returns BTC dominance, total market cap, 24h market cap change, and the current Fear & Greed Index value.
- For a daily bot, these calls comfortably fit within the 10,000 monthly credit allowance (1 call/day × 30 days = 30 credits for the `/global` endpoint).
- Registration for a free Demo API key is required; truly keyless access is not documented as supported on the Demo plan.

### Gaps
- The exact list of all 60+ Demo-accessible endpoints was not retrieved (the docs site was unreachable during this research session due to network restrictions). The fields above are sourced from cached/indexed versions of the docs.
- It is unclear whether the `/global` Fear & Greed field is a direct pull from Alternative.me or CoinGecko's own calculation.

---

## Q2: What does the Alternative.me Fear & Greed Index API provide and how is it called?

### Takeaway
Alternative.me's Fear & Greed Index API is completely free, requires no API key or sign-up, and returns a 0–100 sentiment score (with label) updated once per day, with full historical data accessible via a single query parameter.

### Cited Findings
- API base: `https://api.alternative.me/` — Endpoint: `GET /fng/` — No authentication required. — [Alternative.me Fear & Greed Index](https://alternative.me/crypto/fear-and-greed-index/)
- Optional parameter `limit` (int): number of results to return; default = 1 (latest only); use `0` to get all historical data. — [Alternative.me F&G Index page](https://alternative.me/crypto/fear-and-greed-index/)
- Optional parameter `format` (string): `json` (default) or `csv`. — same source
- Optional parameter `date_format` (string): `us` (MM/DD/YYYY), `cn` or `kr` (YYYY/MM/DD), `world` (DD/MM/YYYY); default = Unix timestamp. — same source
- Response JSON structure: `{ "name": "Fear and Greed Index", "data": [{ "value": "40", "value_classification": "Fear", "timestamp": "1551157200", "time_until_update": "68499" }], "metadata": { "error": null } }` — the `time_until_update` field (seconds to next update) appears only in the latest entry. — same source
- Classification labels: Extreme Fear (0–24), Fear (25–49), Neutral (50), Greed (51–75), Extreme Greed (76–100). — [Alternative.me F&G Index page](https://alternative.me/crypto/fear-and-greed-index/)
- The index is computed from 5 sources: Volatility 25%, Market Momentum/Volume 25%, Social Media (Twitter hashtag analysis) 15%, Surveys 15% (currently paused), Bitcoin Dominance 10%, Google Trends 10%. — same source
- Updated once per day. The `time_until_update` field gives seconds until next update. — same source
- Example Python call: `import requests; r = requests.get("https://api.alternative.me/fng/?limit=10"); data = r.json()["data"]`
- A community Python wrapper exists at [rhettre/fear-and-greed-crypto](https://github.com/rhettre/fear-and-greed-crypto) on GitHub.

### Inferences
- Calling `https://api.alternative.me/fng/?limit=0` returns the entire historical dataset — useful for backtesting regime detection or training a model on sentiment history.
- Because the index already incorporates BTC dominance as one of its components, using it alongside BTC dominance from CoinGecko's `/global` endpoint creates some signal overlap. This should be noted when weighting signals in a regime model.
- The surveys component is currently paused, so the effective weight distribution is Volatility ~28.6%, Momentum/Volume ~28.6%, Social Media ~17.1%, Dominance ~11.4%, Trends ~11.4% (re-normalized across 85 points).

### Gaps
- The exact Twitter/X hashtags and timeframes used in the Social Media component are not publicly documented.
- The methodology for the Trends component (which Google Trends queries and weighting logic) is not publicly specified.

---

## Q3: What free on-chain or volume-profile signals are available without an API key?

### Takeaway
mempool.space provides extensive free Bitcoin on-chain data (hashrate, fees, blocks, mining pools) with no API key; CoinGecko's free `/global` endpoint provides market-level volume aggregates; truly on-chain altcoin data for free requires either Glassnode's limited free tier (with key) or running one's own node.

### Cited Findings
- **mempool.space**: completely free, no API key, no authentication required for all public endpoints. Rate limiting applies (HTTP 429 on excess). — [mempool.space API Docs](https://mempool.space/api)
  - Network hashrate: `GET https://mempool.space/api/v1/mining/hashrate/:timePeriod` (periods: 1m, 3m, 6m, 1y, 2y, 3y)
  - Mining pool hashrate breakdown: `GET https://mempool.space/api/v1/mining/hashrate/pools/:timePeriod`
  - Latest blocks: `GET https://mempool.space/api/v1/blocks`
  - Address UTXOs: `GET https://mempool.space/api/address/:address/utxo` (capped at 500 UTXOs per address)
  - Current mempool fee estimates available via API
  - [mempool.space API Reference](https://mempool.space/docs/api/rest)
- **Glassnode**: offers free "tier 1" metrics via its API, but requires a free API key registration. Use `GET https://api.glassnode.com/v1/metrics/market/<metric>?a=BTC&api_key=<key>` — [Glassnode Research](https://research.glassnode.com/)
  - Free tier covers select metrics; `get_metric_metadata` can be called to check if a metric is tier 1. — [Glassnode via Alexandria provider data]
- **CoinGecko /global volume data**: `data.total_volume` (broken down by currency) is a free proxy for market-wide 24h trading volume, useful as a volume trend signal without on-chain node access. — [CoinGecko Global Endpoint](https://docs.coingecko.com/demo/reference/crypto-global)
- **Binance and Kraken public APIs**: both serve live order book, OHLCV, and ticker data with no API key for market data reads. — [CoinStats Best Crypto APIs](https://coinstats.app/blog/best-crypto-api/)
- For a fully free, truly keyless on-chain BTC analysis setup, one Reddit post describes running a self-hosted Bitcoin node alongside an open-source indexer to replicate Glassnode-style metrics — a significant infrastructure investment. — [Reddit r/Bitcoin thread](https://www.reddit.com/r/Bitcoin/comments/1nl9t51/glassnode_was_too_expensive_for_me_so_i_coded_a/)

### Inferences
- For a daily automated bot, mempool.space hashrate and fee data provide useful on-chain context for Bitcoin conditions (miner stress = high fees + low hashrate as a risk-off signal).
- Volume-profile analysis (VWAP, volume-at-price) cannot be done without tick-level data; however, daily OHLCV from CoinGecko or Binance free APIs can approximate volume trend signals (e.g., volume expanding on green days vs. red days).
- The practical free on-chain stack for a daily Python bot is: mempool.space (BTC network health) + CoinGecko /global (market volume aggregates) + Binance/Kraken public REST (per-asset OHLCV).

### Gaps
- Free on-chain data for Ethereum (ETH gas usage, exchange inflows/outflows) without an API key was not found in this research. Etherscan provides free tier data with key registration.
- Glassnode free tier metric list was not retrieved; the specific free metrics available need to be verified against their documentation.

---

## Q4: What technical indicators can be computed from OHLCV data alone using Python libraries?

### Takeaway
The `pandas-ta` library (and alternatives `ta` and `finta`) can compute 100+ technical indicators — including RSI, MACD, and Bollinger Bands — directly from OHLCV pandas DataFrames with a one-line API, requiring no external data sources.

### Cited Findings
- **pandas-ta**: Install with `pip install pandas-ta`. Works as a pandas DataFrame accessor (`df.ta`). — [pandas-ta GitHub](https://github.com/lluissalord/pandas-ta)
- Core usage pattern: `df.ta.rsi(length=14, append=True)` adds column `RSI_14`; `df.ta.macd(fast=12, slow=26, signal=9, append=True)` adds columns `MACD_12_26_9`, `MACDH_12_26_9`, `MACDS_12_26_9`; `df.ta.bbands(length=20, std=2.0, append=True)` adds columns `BBL_20_2.0`, `BBM_20_2.0`, `BBU_20_2.0`. — [pandas-ta Quickstart](https://xgboosted.github.io/pandas-ta-classic/quickstart.html)
- **Strategy object** for batch computation: `df.ta.strategy(ta.Strategy("MyStrategy", ta=[{"kind": "rsi", "length": 14}, {"kind": "macd"}, {"kind": "bbands"}]))` runs all indicators in a single pass. — [pandas-ta via skills.sh reference](https://skills.sh/agiprolabs/claude-trading-skills/pandas-ta)
- **ta library** (lighter-weight alternative): Install with `pip install ta`. Provides `ta.momentum.RSIIndicator`, `ta.trend.MACD`, `ta.volatility.BollingerBands` as class-based wrappers over pandas Series. — [ta GitHub](https://github.com/alimogh/ta)
- **finta library**: Install with `pip install finta`. Provides `TA.RSI(ohlc)`, `TA.MACD(ohlc)`, `TA.BBANDS(ohlc)` as static methods on a single OHLCV DataFrame. — [finta on PyPI](https://pypi.org/pypi/finta/)
- Signal generation example combining indicators: buy signal = `(RSI_14 < 30) & (close < BBL_20_2.0) & (MACDH_12_26_9 > 0)`. — [skills.sh trading indicator reference](https://skills.sh/smithery/ai/crypto-data)
- pandas-ta also supports OBV (On-Balance Volume), Stochastic RSI, ATR, ADX, VWAP, Ichimoku, and 90+ additional indicators from OHLCV alone.

### Inferences
- Since OHLCV data is freely available from CoinGecko, Binance, or Kraken without authentication, a complete technical analysis pipeline costs $0 and requires only standard Python packages.
- Using pandas-ta's `Strategy` object is the most efficient approach for a daily bot: compute all needed indicators in one pass to avoid redundant DataFrame operations.
- A `pandas-ta-classic` fork (`pip install pandas-ta-classic`) is actively maintained as of 2025–2026 and uses the same API syntax as the original. If the original `pandas-ta` repo is unmaintained, prefer the fork.

### Gaps
- The original `pandas-ta` GitHub repository maintenance status (active vs. archived) was not confirmed. The community fork `pandas-ta-classic` may be the more reliable install target.
- Volume-profile-specific indicators (VWAP intraday, TPO/Market Profile) require tick-level data and are not computable from daily OHLCV alone.

---

## Q5: What is crypto market regime analysis — how to detect bull/bear/sideways from BTC dominance + total market cap + fear & greed?

### Takeaway
Regime detection combines BTC moving average signals, BTC dominance trend, total market cap momentum, and the Fear & Greed Index into a composite score; common approaches use a weighted 10-signal vote or a moving-average crossover of BTC.D and TOTAL3, mapping composite scores above/below thresholds to bull/bear/chop.

### Cited Findings
- **10-signal composite approach**: The Regime API classifies crypto markets using 10 weighted signals from 9 data sources. BTC's 50/200-day SMA crossover carries the highest single weight at 20%. Net score > 0.2 = bull, < -0.2 = bear, between = chop. — [DEV Community: Crypto Regime Detection Explained](https://dev.to/gunnarthorderson/crypto-regime-detection-explained-the-bullbear-indicator-your-bot-is-missing-38kp)
- **BTC Dominance signal**: Rising BTC dominance is treated as capital moving to safety (bearish for alts, mixed for BTC). Falling BTC.D = risk-on, altcoin season potential. It is explicitly listed as a component of the Alternative.me Fear & Greed Index (10% weight). — [DEV Community: 10 Crypto Market Regime Indicators](https://dev.to/gunnarthorderson/10-crypto-market-regime-indicators-explained-with-data-3ha)
- **BTC.D + TOTAL3 crossover approach**: Bullish = BTC.D < its 40-period SMA AND TOTAL3 (total market cap ex-BTC and ETH) > its 100-period SMA. Bearish = the reverse. Neutral/chop when both conditions are mixed. — [TradingView Community Script: Crypto Market Direction Composite](https://www.tradingview.com/scripts/total3/)
- **Total market cap composite score**: One approach blends 5-day, 10-day, and 20-day momentum components of CRYPTOCAP:TOTAL (total market cap), weighting the 20-day most heavily, and maps the result to a 0–100 score. — same TradingView source
- **Academic approach (LSTM + MA labels)**: An arXiv paper (2411.13586) forecasts BTC price with LSTM and labels bull/bear phases using 50/200-day MA crossovers on the forecast. This is the only peer-reviewed methodology found. — [arXiv 2411.13586](https://arxiv.org/pdf/2411.13586)
- **Weakness of single indicators**: Multiple sources warn that the 200-day MA signal is late on transitions and useless in chop; BTC dominance alone gives no signal about absolute price direction. — [DEV Community: Practical Guide to Bull/Bear/Chop](https://dev.to/gunnarthorderson/crypto-market-regime-detection-a-practical-guide-to-bull-bear-and-chop-3h9l)
- **Fear & Greed thresholds**: Extreme Fear (< 25) has historically been associated with buying opportunities; Extreme Greed (> 75) with market tops. Neutral (40–60) corresponds to sideways/indecision. — [Alternative.me F&G Index](https://alternative.me/crypto/fear-and-greed-index/)

### Inferences
- A practical free-data regime algorithm for a daily Python bot can be built from three free data sources:
  1. CoinGecko `/global` → BTC dominance (`market_cap_percentage.btc`), total market cap, 24h change
  2. Alternative.me `/fng` → Fear & Greed score (0–100)
  3. Binance/CoinGecko OHLCV → BTC 50-day and 200-day SMAs
- A simple composite: score = (BTC SMA cross: +1/−1) × 0.4 + (BTC.D trend: rising=−0.5/falling=+0.5) × 0.3 + (F&G normalized to −1 to +1) × 0.3; map score > 0.2 = bull, < −0.2 = bear, else = chop.
- Sideways markets are the hardest case: trend-following indicators whipsaw. A "chop band" (± 0.2 around zero) is essential to avoid false signals.

### Gaps
- No fully specified, backtested, open-source implementation of a three-factor (BTC.D + total market cap + F&G) regime classifier was found. Existing sources describe components and logic but do not provide validated Python code.
- The optimal thresholds for the composite score (0.2/−0.2 vs. other values) are vendor-specified and not independently validated.

---

## Q6: Are there free WebSocket or REST feeds for crypto sentiment (Reddit, Twitter proxies, etc.)?

### Takeaway
No truly free, unauthenticated, production-grade Reddit or Twitter/X sentiment API was found for automated bots; the most practical free sentiment source is Alternative.me's Fear & Greed Index, which already incorporates Twitter and Google Trends signals. CoinGecko trending coins provide a weak social-proxy signal.

### Cited Findings
- **Alternative.me Fear & Greed Index**: incorporates Twitter hashtag interaction rate and Google Trends data as 15% and 10% components respectively, but does not expose the raw social data — only the final composite index. Free, no key. — [Alternative.me F&G Index](https://alternative.me/crypto/fear-and-greed-index/)
- **CoinGecko trending endpoint**: `/api/v3/search/trending` shows the 15 coins with the most search traffic in the last 24 hours. This is a weak proxy for social momentum (coins being searched = coins being discussed). Requires free Demo key. — [CoinGecko Trending Search Docs](https://docs.coingecko.com/demo/reference/trending-search)
- **Reddit Pushshift/Reddit API**: Reddit's Pushshift API was shut down in 2023. Reddit's official API now requires paid access for high-volume automated use. No free, unauthenticated Reddit sentiment endpoint was found. — [DEV Community: Free Crypto Intelligence API](https://dev.to/storbaz/free-crypto-intelligence-api-4f9a)
- **Twitter/X API**: Free tier (Basic plan) allows limited read access with API key registration. High-volume automated sentiment scraping is not possible on the free tier. No unauthenticated Twitter endpoint was found. — general knowledge, corroborated by lack of free Twitter sources in search results
- **Messari Sentiment API**: draws on social conversations across the crypto ecosystem but is a paid, keyed service. — [Messari API Docs](https://docs.messari.io/api-reference/endpoints/signal/sentiment/overview)
- **CFGI (cfgi.io)**: offers Fear & Greed Index data via API with 1,000 free credits, then paid. — [CFGI Developer](https://cfgi.io/developer/)
- **LunarCrush**: social analytics for crypto, but requires paid plan for API access. — general knowledge
- **CoinMarketCap keyless public API**: provides some free data but sentiment endpoints are not in its keyless tier. — [CMC Keyless Public API](https://coinmarketcap.com/api/documentation/pro-api-reference/keyless-public-api)

### Inferences
- For a free automated daily bot, the best available "sentiment proxy" stack is: Alternative.me F&G (most comprehensive, free, no key) + CoinGecko trending coin list (social momentum proxy) + CoinGecko `/global` 24h market cap change (momentum sentiment).
- Building a Reddit scraper using `praw` with free-tier credentials (read-only, rate-limited) is technically feasible but legally grey and not reliable for production automation.
- The absence of free social sentiment APIs means regime analysis must rely on market-structure signals (price, volume, dominance) rather than raw social data.

### Gaps
- Whether CoinGecko's internal trending algorithm incorporates social media data (beyond search volume) is not documented.
- Santiment offers free-tier on-chain and social data for select metrics, but was not fully investigated. It may offer limited free sentiment signals with key registration.

---

## Q7: What does CoinGecko's `/coins/global` endpoint return and how does it help regime analysis?

### Takeaway
The CoinGecko `/api/v3/global` endpoint (not `/coins/global`) returns a single snapshot of the entire crypto market's key aggregates — total market cap, volume, BTC dominance, 24h change, and a Fear & Greed Index value — making it the most valuable single API call for a regime detection pipeline.

### Cited Findings
- Correct path: `GET https://api.coingecko.com/api/v3/global` with header `x-cg-demo-api-key: <key>`. — [CoinGecko Global Market Data](https://docs.coingecko.com/demo/reference/crypto-global)
- **Response fields** (all under top-level `data` key):
  - `active_cryptocurrencies` (int): total tracked coins
  - `upcoming_icos`, `ongoing_icos`, `ended_icos` (int): ICO counts
  - `markets` (int): number of tracked exchanges
  - `total_market_cap` (object): market cap by currency code (btc, eth, ltc, bch, bnb, eos, xrp, xlm, link, dot, yfi, usd, aed, ars, aud, bdt, bhd, bmd, brl, cad, chf, clp, cny, czk, dkk, eur, gbp, gel, hkd, huf, idr, ils, inr, jpy, krw, kwd, lkr, mmk, mxn, myr, ngn, nok, nzd, php, pkr, pln, rub, sar, sek, sgd, thb, try, twd, uah, vef, vnd, zar, xdr, xag, xau, bits, satoshi)
  - `total_volume` (object): same currency breakdown as market cap
  - `market_cap_percentage` (object): dominance % by coin symbol (btc, eth, bnb, xrp, usdt, sol, ada, etc.)
  - `market_cap_change_percentage_24h_usd` (float): 24h change in total market cap in USD (%)
  - `updated_at` (Unix timestamp): when data was last updated
- **Fear & Greed Index field**: also returned in `/global` on the Demo plan, providing a free composite sentiment reading in the same call. — [CoinGecko Best Free Crypto API](https://www.coingecko.com/learn/best-free-crypto-api)
- BTC dominance sample value from docs: approximately 57.95% — [CoinGecko Global Docs](https://docs.coingecko.com/demo/reference/crypto-global)
- ETH dominance is also available as `market_cap_percentage.eth`; other major coins (BNB, XRP, USDT, SOL) are included.

### Inferences
- A single daily call to `/api/v3/global` gives a bot: BTC dominance (regime signal), total market cap in USD (trend baseline), 24h market cap % change (momentum signal), and total volume (conviction signal) — four regime inputs in one HTTP request.
- Computing a 7-day or 30-day rolling average of `market_cap_change_percentage_24h_usd` from stored daily snapshots gives a smoothed momentum signal without requiring the paid `/global/market_cap_chart` endpoint.
- Storing the daily snapshot in a local CSV or SQLite database allows computing moving averages of all these fields over time for a full backtestable regime classifier.

### Gaps
- The exact field name and format for the Fear & Greed Index within the `/global` response (whether it is a nested object or top-level field) was not confirmed from the docs, since the docs page was unreachable during this session. The claim comes from CoinGecko's own marketing guide, which may describe a newer feature.
- Whether `market_cap_percentage` includes stablecoin dominance (USDT, USDC) was not confirmed from the endpoint docs but is likely given USDT is listed among the response coins in some examples.

---

## Practical Summary: Free Daily Python Bot Stack

| Signal | Source | Endpoint | Auth |
|--------|---------|----------|------|
| BTC Dominance | CoinGecko | `GET /api/v3/global` | Free Demo key |
| Total Market Cap | CoinGecko | `GET /api/v3/global` | Free Demo key |
| Market Cap 24h Change | CoinGecko | `GET /api/v3/global` | Free Demo key |
| Trending Coins | CoinGecko | `GET /api/v3/search/trending` | Free Demo key |
| Fear & Greed Index | Alternative.me | `GET https://api.alternative.me/fng/` | None (keyless) |
| RSI / MACD / Bollinger | Computed locally | pandas-ta on OHLCV | No API |
| BTC Network Health | mempool.space | `GET /api/v1/mining/hashrate/1m` | None (keyless) |
| Per-coin OHLCV | Binance | `GET /api/v3/klines` | None (keyless) |

Python libraries needed: `requests`, `pandas`, `pandas-ta` (or `pandas-ta-classic`).
