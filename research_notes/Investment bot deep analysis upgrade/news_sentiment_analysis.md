# News & Sentiment Data Sources for Investment Analysis Automation

## NewsAPI.org Free Tier

### Takeaway
NewsAPI.org's free Developer tier is restricted to localhost development and testing only — it cannot be used in production or automated environments like GitHub Actions, making it unsuitable for a deployed bot without a paid subscription starting at $449/month.

### Cited Findings
- Free Developer plan provides 100 requests/day, articles with a 24-hour delay, search history limited to 1 month old — [NewsAPI Pricing](https://newsapi.org/pricing)
- CORS is only enabled for localhost on the Developer plan; production use (including CI/CD and automated scripts) requires a paid Business plan — [NewsAPI Pricing](https://newsapi.org/pricing)
- NewsAPI's own FAQ explicitly states: "The Developer plan may be used for development and testing in a development environment only, and cannot be used in a staging or production environment (including internally)" — [NewsAPI Pricing](https://newsapi.org/pricing)
- Paid Business plan starts at $449/month for 250,000 requests/month with real-time articles and 5 years of history — [NewsAPI Pricing](https://newsapi.org/pricing)
- A third-party comparison confirms: "Biggest deployment shock — production starts at $449/mo" and free tier CORS is localhost only — [Thunderbit Best News APIs 2026](https://thunderbit.com/blog/best-news-apis-compared)
- Alternative free-tier options with fewer restrictions: GNews (100 req/day, 10 articles/request, 12-hour delay, 30 days history), Webz.io Lite (1,000 calls/month, 10 articles/call, non-commercial only) — [Thunderbit Best News APIs 2026](https://thunderbit.com/blog/best-news-apis-compared)

### Inferences
- NewsAPI.org is effectively not usable in an automated GitHub Actions bot on the free tier. The 24-hour article delay also makes it unsuitable for time-sensitive investment signals.
- GNews is the best direct alternative: 100 req/day, yes production use, though with 12-hour delay.

### Gaps
- Exact behavior of NewsAPI when called from a GitHub Actions IP (whether it silently returns empty or returns a 403) was not tested.
- Whether the paid $449/month plan includes crypto-related news sources was not confirmed.

---

## Free Crypto News APIs (CryptoPanic, CoinDesk RSS, Decrypt RSS)

### Takeaway
CryptoPanic no longer publicly lists a free developer tier — their current lowest paid plan is $50/week. However, CryptoPanic provides a free public RSS feed at `/news/rss/` (20 items) that requires no authentication. For free automation, the RSS feed or third-party aggregators are the practical path.

### Cited Findings
- CryptoPanic's current API plans (as of December 2026): Growth Weekly at $50/week (600 req/week), Growth Monthly at $199/month (3,000 req/month), Enterprise at $899+/month. No free tier is listed on the plans page — [CryptoPanic Plans & Pricing](https://cryptopanic.com/developers/api/plans)
- The API reference documentation uses a `developer` plan in URL patterns (`/api/developer/v2/`) and marks some parameters as unavailable on the Developer plan (last_pull, panic_period, panic_sort, size, with_content, search), implying a developer/free tier exists or existed but is not publicly advertised — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)
- A third-party source (eakdigital.com) mentions "Free crypto news API tier with 200 requests daily" for CryptoPanic, though this contradicts the current plans page and may be outdated — [eakdigital.com Top 10 Crypto News APIs](https://eakdigital.com/top-10-crypto-news-apis-real-time-data-for-trading/)
- CryptoPanic provides a free public RSS feed at `/news/rss/` returning 20 items; RSS can be customized with API parameters including `currencies`, `filter` (rising/hot/bullish/bearish/important), `regions` — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)
- CryptoPanic API response items include: `title`, `description`, `published_at`, `source` (domain, type), `instruments` (crypto tickers with prices and market cap), `votes` (bullish/bearish/important/toxic community votes), `panic_score` (0-100 proprietary market impact score) — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)
- A community-built alternative exists: `nirholas/cryptocurrency.cv` on GitHub is a free crypto news API aggregating 300+ sources with REST API, RSS, Atom feeds, and built-in sentiment — [GitHub cryptocurrency.cv](https://github.com/nirholas/cryptocurrency.cv)
- CoinDesk and Decrypt both operate RSS feeds that can be fetched without API keys; exact feed URLs were not retrieved in this research session.
- Rate limits on CryptoPanic API: two-layer system — requests per second (Level 1) and monthly cap (Level 2); exceeding either returns HTTP 403 or 429 — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)

### Inferences
- The safest free approach for CryptoPanic is to use the public RSS feed at `https://cryptopanic.com/news/rss/` via `feedparser`. Filtering by `?currencies=BTC,ETH&filter=rising` is possible without authentication.
- If the developer account with a free token still exists (suggested by the API docs listing ❌ Developer for some params), it may be obtainable by signing up — worth testing at account creation.
- For high-volume or real-time use, CryptoPanic paid plans are required; for daily batch analysis, the RSS feed plus supplementary sources (CoinDesk RSS, Decrypt RSS) may be sufficient.

### Gaps
- Whether CryptoPanic still offers any free API token to registered users (without payment) could not be confirmed from the pricing page alone — testing registration is needed.
- Exact URLs for CoinDesk RSS and Decrypt RSS were not retrieved; these are known to exist but were not verified in this research.

---

## Free RSS Feeds for Financial News (feedparser)

### Takeaway
Multiple major financial news sources (CNBC, Reuters, MarketWatch, Yahoo Finance, WSJ, Zacks, Seeking Alpha) provide parseable RSS feeds, and the Python `FinNews` package wraps them into a unified interface. No API key is required for feedparser-based RSS access.

### Cited Findings
- CNBC operates RSS feeds at `cnbc.com/rss-feeds/` covering Markets, Business, Investing, Technology, Politics, and other sections — [CNBC RSS Feeds](https://www.cnbc.com/rss-feeds/)
- Thomson Reuters operates RSS feeds at `ir.thomsonreuters.com/rss-feeds` — [Thomson Reuters RSS Feeds](https://ir.thomsonreuters.com/rss-feeds)
- The Python `FinNews` package (MIT license, pip-installable) wraps RSS feeds from: CNBC, SeekingAlpha, Investing.com, WSJ, Yahoo Finance, Financial Times, Fortune, MarketWatch, Zacks, Nasdaq, Reddit, CNNMoney, Reuters — [GitHub scaratozzolo/FinNews](https://github.com/scaratozzolo/FinNews)
- FinNews supports ticker-specific feeds for SeekingAlpha, Yahoo Finance, and Nasdaq using `$TICKER` syntax, e.g., `fn.SeekingAlpha(topics=['$AAPL'])` — [GitHub scaratozzolo/FinNews](https://github.com/scaratozzolo/FinNews)
- FinNews was last updated in May 2020 (6 years ago); some feed URLs may have changed, requiring testing — [GitHub scaratozzolo/FinNews](https://github.com/scaratozzolo/FinNews)
- The `feedparser` library itself is the standard Python tool for parsing Atom and RSS feeds and requires no authentication; any public RSS URL works — standard Python ecosystem knowledge
- Feedspot aggregates 98 financial news RSS feeds with categories including markets, crypto, economics — [Feedspot Financial RSS](https://rss.feedspot.com/financial_news_rss_feeds/)

### Inferences
- Using `feedparser` directly with known RSS URLs is more robust than relying on FinNews (last updated 2020), since feed URLs change over time. Direct feedparser usage allows easy updates.
- Recommended raw RSS feeds for financial news (no auth): CNBC Market news, Reuters Business/Finance, MarketWatch, Yahoo Finance per-ticker RSS, Seeking Alpha per-ticker RSS.
- For crypto: CryptoPanic RSS, CoinDesk RSS, Decrypt RSS, and community sources like r/CryptoCurrency on Reddit.

### Gaps
- The CNBC RSS page did not render its actual feed URL list in this research session (JavaScript-rendered content). Exact feed URLs need manual inspection at cnbc.com/rss-feeds/.
- Bloomberg no longer provides public RSS feeds (as of several years ago) — omission is intentional.
- WSJ RSS feeds may be behind a paywall; needs verification.

---

## Yahoo Finance News Per Ticker (No API Key)

### Takeaway
The `yfinance` Python library provides per-ticker news via `Ticker.news` without an API key, but it has a documented reliability problem in automated/CI environments due to Yahoo Finance's rate limiting and anti-scraping measures.

### Cited Findings
- `yfinance` (available on PyPI, `pip install yfinance`) exposes `yf.Ticker("AAPL").news` returning a list of recent news items with title, publisher, link, providerPublishTime, and thumbnail — [yfinance PyPI](https://pypi.org/project/yfinance/)
- Reddit user community in r/algotrading reports `yfinance` as "so unreliable" for automated use with frequent failures — [Reddit r/algotrading](https://www.reddit.com/r/algotrading/comments/1kdw27f/yfinance_is_so_unreliable_any_other_free_apis/)
- Yahoo Finance news can also be accessed via direct RSS: `https://feeds.finance.yahoo.com/rss/2.0/headline?s=AAPL` — standard public feed, no auth required
- Yahoo Finance may serve HTTP 429 (Too Many Requests) or return incomplete data when called from shared IP ranges like those used by GitHub Actions

### Inferences
- For GitHub Actions automation, the Yahoo Finance RSS feed URL (`feeds.finance.yahoo.com/rss/2.0/headline?s=TICKER`) is more stable than yfinance's scraping-based `.news` property, since it uses a standard HTTP request rather than session-based scraping.
- Caching results and limiting frequency to once per daily run should help avoid rate limits.

### Gaps
- The reliability of Yahoo Finance RSS (as opposed to yfinance scraping) in GitHub Actions was not specifically tested.
- Whether Yahoo Finance RSS feeds are still active as of late 2026 was not confirmed with a live fetch.

---

## Sentiment Scoring Without Paid NLP APIs (VADER, FinBERT)

### Takeaway
VADER (via `vaderSentiment` or `nltk`) is the fastest free solution for headline sentiment scoring — purely rule-based, no model download, works in any CI environment. FinBERT (HuggingFace) provides superior accuracy on financial text but requires downloading a ~400MB model and GPU/CPU inference that may be slow in GitHub Actions.

### Cited Findings
- VADER (Valence Aware Dictionary for sEntiment Reasoning) is installable via `pip install vaderSentiment` or included in `pip install nltk`; the `SentimentIntensityAnalyzer` class requires no external API and runs locally — [NLTK VADER docs](https://www.nltk.org/api/nltk.sentiment.vader.html); [Interactive Brokers VADER guide](https://www.interactivebrokers.com/campus/ibkr-quant-news/vader-sentiment-analysis-in-algorithmic-trading/)
- VADER `polarity_scores(text)` returns a dict with `compound` (normalized -1.0 to +1.0), `pos`, `neg`, `neu` proportions — [NLTK VADER source](https://www.nltk.org/_modules/nltk/sentiment/vader.html)
- VADER handles: negation ("isn't bad"), booster words ("very good"), ALL CAPS emphasis, punctuation emphasis (!!!), emoticons, and contrastive conjunctions ("but") — [cjhutto/vadersentiment GitHub](https://github.com/cjhutto/vadersentiment)
- VADER was originally designed for social media but is widely used in algorithmic trading for headline sentiment; it consumes fewer resources than ML models with no training data needed — [IBKR Campus VADER article](https://www.interactivebrokers.com/campus/ibkr-quant-news/vader-sentiment-analysis-in-algorithmic-trading/)
- Academic paper comparing VADER vs TextBlob on financial news (Nepal Stock Exchange) exists, suggesting VADER is used as a baseline for financial NLP benchmarks — [JDS VADER vs TextBlob paper](https://jds-online.org/journal/JDS/article/1441/file/pdf)
- FinBERT (model: `ProsusAI/finbert` on HuggingFace) is a BERT model fine-tuned on financial communications; free to download and run with `transformers` and `torch`, requires no API key — training knowledge; primary source is HuggingFace model card
- FinBERT outputs three-class probabilities: positive, negative, neutral — with higher accuracy than VADER on financial domain text; the tradeoff is model size (~440MB) and inference latency — training knowledge
- A hybrid approach is feasible: use VADER for fast bulk scoring (100s of headlines/second), upgrade to FinBERT only for high-priority items (e.g., breaking news, high-vote CryptoPanic items)

### Inferences
- For a daily GitHub Actions bot with modest compute budgets, VADER is the practical primary tool; a one-time FinBERT model download cached between runs can be used for a secondary pass on important headlines.
- VADER's compound score of >= 0.05 is conventionally positive, <= -0.05 is negative, and in between is neutral — suitable for a simple three-way classification of headline sentiment.
- Neither VADER nor FinBERT requires network calls during scoring — both run entirely locally, which is essential for GitHub Actions where external API calls add latency and failure risk.

### Gaps
- Comparative accuracy numbers (F1 score) between VADER and FinBERT on financial news headlines were not retrieved from a primary source in this research session.
- Whether GitHub Actions free tier has sufficient memory (typically 7GB) to load FinBERT's model without OOM errors was not specifically tested.

---

## Google Trends (pytrends) for Retail Interest Detection

### Takeaway
`pytrends` is an unofficial Google Trends API wrapper (no official API key required) that provides historical and real-time interest data, related queries, and trending searches — but its rate limiting and IP-blocking behavior makes it unreliable in GitHub Actions shared IP environments.

### Cited Findings
- `pytrends` v4.9.2 (Apache 2.0 license) installs via `pip install pytrends`; it is an unofficial/pseudo API for Google Trends — no official authentication required — [pytrends PyPI](https://pypi.org/project/pytrends/)
- Key methods available: `interest_over_time()` (indexed 0-100 historical data), `historical_hourly_interest()` (hourly data via multiple requests), `interest_by_region()` (geographic breakdown), `related_queries()` (rising and top related queries), `trending_searches()` (real-time trending topics by country), `realtime_trending_searches()` — [pytrends PyPI](https://pypi.org/project/pytrends/)
- Supported timeframes include: `'now 1-H'` (last hour), `'now 4-H'` (last 4 hours), `'now 7-d'` (last week), `'today 1-m'`, `'today 3-m'`, `'today 12-m'`, `'today 5-y'` — [pytrends PyPI](https://pypi.org/project/pytrends/)
- Rate limit is not publicly documented; one user reports hitting the limit after approximately 1,400 sequential requests on a 4-hour timeframe; 60 seconds sleep between requests appears to work around limits — [pytrends PyPI Caveats](https://pypi.org/project/pytrends/)
- pytrends maintainers note "Only good until Google changes their backend again" and are actively seeking new maintainers — [pytrends PyPI](https://pypi.org/project/pytrends/)
- pytrends `build_payload(kw_list=['Bitcoin', 'Ethereum'], timeframe='now 7-d', gprop='news')` with `gprop='news'` filters to Google News searches specifically, not general web — [pytrends PyPI](https://pypi.org/project/pytrends/)
- Up to 5 keywords can be compared in a single payload; Google returns relative interest indexed to 0-100 — [pytrends PyPI](https://pypi.org/project/pytrends/)
- firecrawl-trends Alexandria provider also offers Google Trends data as a structured API capability (`firecrawl-trends/trends/interest_over_time`) — discovered in this research session

### Inferences
- pytrends is fragile in GitHub Actions because: (1) Google rate-limits shared datacenter IPs aggressively; (2) Google may require CAPTCHA for automated requests; (3) the library is in maintenance mode.
- For daily retail interest detection, a single daily `interest_over_time()` call with 7-day timeframe is safer than hourly polling; using `gprop='news'` specifically measures news search interest which correlates with event-driven retail attention.
- An alternative to pytrends is the firecrawl-trends Alexandria structured provider, which may provide cleaner access to Google Trends data via an authenticated API.

### Gaps
- Specific behavior of pytrends when called from GitHub Actions shared IPs (whether it always fails or sometimes succeeds) was not tested.
- Whether the firecrawl-trends Alexandria provider requires paid credits per call was not confirmed.

---

## Ranking News Items by Market Impact

### Takeaway
A multi-factor scoring system combining source credibility, sentiment intensity, keyword catalysts, community votes (for crypto), and recency weighting provides the most actionable news ranking for investment decisions without requiring paid NLP APIs.

### Cited Findings
- CryptoPanic provides a proprietary `panic_score` (0-100) on each news item quantifying "news market importance and impact"; Growth and Enterprise plans also provide `panic_score_1h` (impact within first hour) — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)
- CryptoPanic community votes provide signal: `votes.important` (crowd-flagged as market-important), `votes.bullish` / `votes.bearish` (directional bias), `votes.toxic` (noise filter) — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)
- CryptoPanic's `filter=rising` or `filter=hot` parameters pre-select high-impact news before fetching, reducing downstream processing — [CryptoPanic API Reference](https://cryptopanic.com/developers/api/)
- For general financial news ranking, typical practitioner approaches (from algorithmic trading literature) include: source tier weighting (Reuters/Bloomberg/WSJ > regional outlets > blogs), keyword impact scoring (e.g., "beats estimates" / "misses estimates", "FDA approved", "SEC charges", "bankruptcy", "acquisition", "rate hike"), time decay (newer = higher weight) — training knowledge, no primary source retrieved
- VADER `compound` score magnitude (absolute value) can proxy for news "strength" regardless of direction; high-magnitude scores (|compound| > 0.5) on financial headlines tend to correlate with market-moving events — [IBKR VADER article](https://www.interactivebrokers.com/campus/ibkr-quant-news/vader-sentiment-analysis-in-algorithmic-trading/)
- For US stocks, the number of distinct news sources reporting the same company in a short window is a strong catalyst indicator (volume of coverage = significance signal) — training knowledge

### Inferences
- A practical ranking formula for a free-tier bot: `impact_score = (source_tier_weight * 0.3) + (abs(vader_compound) * 0.3) + (keyword_hit_score * 0.3) + (recency_weight * 0.1)`, where `keyword_hit_score` is 1.0 if the headline contains high-impact terms (earnings, FDA, bankruptcy, acquisition, rate) and 0.0 otherwise.
- For crypto specifically, CryptoPanic's `votes.important` count and `panic_score` are the best available free signals for rapid impact ranking.
- Deduplication is critical: aggregate news from multiple sources, cluster articles about the same event, and report the event once with the count of sources as a signal amplifier.

### Gaps
- No peer-reviewed study specifically comparing source-tier weighting strategies for news ranking on US equities was retrieved.
- Whether CryptoPanic's `panic_score` field is returned on the free RSS feed or only on paid API responses was not confirmed from the docs — the API reference shows `panic_score` in the response schema without specifying plan restrictions for the field itself (only `panic_period` filter and sort are Enterprise-only).
