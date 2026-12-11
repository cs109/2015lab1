"""
Daily Investment Suggestion Bot — Deep Analysis Edition
Fetches top losers from crypto (CoinGecko) and stocks (Yahoo Finance),
enriches with macro regime, fear/greed, sector rotation, news headlines,
and VIX data, then uses Claude with extended thinking for deep analysis.
"""

import os
import json
import time
import requests
import feedparser
import anthropic
from datetime import datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_vader = SentimentIntensityAnalyzer()


# ── Data source URLs ────────────────────────────────────────────────────────

COINGECKO_LOSERS_URL = (
    "https://api.coingecko.com/api/v3/coins/markets"
    "?vs_currency=usd&order=price_change_percentage_24h_asc"
    "&per_page=20&page=1&sparkline=false&price_change_percentage=24h"
)
COINGECKO_GLOBAL_URL = "https://api.coingecko.com/api/v3/global"
FEAR_GREED_URL = "https://api.alternative.me/fng/?limit=1&format=json"

# Multiple RSS feeds tried in order — fallback if one is blocked by datacenter IPs
CRYPTO_NEWS_RSS_FEEDS = [
    "https://cointelegraph.com/rss",
    "https://www.coindesk.com/arc/outboundfeeds/rss/",
    "https://decrypt.co/feed",
    "https://bitcoinmagazine.com/feed",
]

YAHOO_LOSERS_URL = (
    "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved"
    "?formatted=false&lang=en-US&region=US&scrIds=day_losers&start=0&count=25"
)
# Sector ETFs to gauge rotation (SPY=market, ^VIX=volatility)
SECTOR_TICKERS = {
    "SPY": "S&P 500",
    "^VIX": "VIX (Fear)",
    "XLK": "Technology",
    "XLF": "Financials",
    "XLE": "Energy",
    "XLV": "Healthcare",
    "XLI": "Industrials",
    "XLY": "Consumer Disc.",
    "XLP": "Consumer Staples",
    "XLU": "Utilities",
    "GLD": "Gold",
    "TLT": "Long-Term Bonds",
}
YAHOO_QUOTE_URL = (
    "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    "?interval=1d&range=5d"
)
YAHOO_DELAY_SEC = 1.0   # pause between Yahoo calls to avoid 429s

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


# ── Data fetchers ────────────────────────────────────────────────────────────

def fetch_crypto_losers() -> list[dict]:
    """Top 20 crypto losers (24h) from CoinGecko."""
    r = requests.get(COINGECKO_LOSERS_URL, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return [
        {
            "rank": c.get("market_cap_rank"),
            "name": c.get("name"),
            "symbol": c.get("symbol", "").upper(),
            "price_usd": c.get("current_price"),
            "change_24h_pct": c.get("price_change_percentage_24h"),
            "market_cap_usd": c.get("market_cap"),
            "volume_24h_usd": c.get("total_volume"),
            "high_24h": c.get("high_24h"),
            "low_24h": c.get("low_24h"),
            "ath": c.get("ath"),
            "ath_change_pct": c.get("ath_change_percentage"),
        }
        for c in r.json()
        if c.get("price_change_percentage_24h") is not None
        and c.get("price_change_percentage_24h") < 0
    ]


def fetch_crypto_global() -> dict:
    """Global crypto market stats: BTC dominance, total market cap, altcoin season."""
    try:
        r = requests.get(COINGECKO_GLOBAL_URL, headers=HEADERS, timeout=10)
        r.raise_for_status()
        d = r.json().get("data", {})
        return {
            "total_market_cap_usd": d.get("total_market_cap", {}).get("usd"),
            "total_volume_24h_usd": d.get("total_volume", {}).get("usd"),
            "btc_dominance_pct": d.get("market_cap_percentage", {}).get("btc"),
            "eth_dominance_pct": d.get("market_cap_percentage", {}).get("eth"),
            "active_cryptocurrencies": d.get("active_cryptocurrencies"),
            "market_cap_change_24h_pct": d.get("market_cap_change_percentage_24h_usd"),
        }
    except Exception as e:
        print(f"  WARNING: Crypto global fetch failed — {e}")
        return {}


def fetch_fear_greed() -> dict:
    """Crypto Fear & Greed Index from Alternative.me (0=Extreme Fear, 100=Extreme Greed)."""
    try:
        r = requests.get(FEAR_GREED_URL, headers=HEADERS, timeout=10)
        r.raise_for_status()
        item = r.json().get("data", [{}])[0]
        return {
            "value": int(item.get("value", 0)),
            "classification": item.get("value_classification", "Unknown"),
            "timestamp": item.get("timestamp"),
        }
    except Exception as e:
        print(f"  WARNING: Fear & Greed fetch failed — {e}")
        return {}


def fetch_crypto_news() -> list:
    """
    Fetch crypto news from multiple RSS feeds with fallback.
    Tries CoinTelegraph → CoinDesk → Decrypt → Bitcoin Magazine.
    VADER-scores every headline; sorts by sentiment impact magnitude.
    """
    for feed_url in CRYPTO_NEWS_RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            if not feed.entries:
                print(f"  WARNING: No entries from {feed_url}, trying next source.")
                continue
            items = []
            for entry in feed.entries[:15]:
                title = entry.get("title", "").strip()
                if not title:
                    continue
                score = _vader.polarity_scores(title)
                items.append({
                    "title":           title,
                    "source":          feed.feed.get("title", feed_url),
                    "published":       entry.get("published", ""),
                    "sentiment":       round(score["compound"], 3),
                    "sentiment_label": (
                        "bullish" if score["compound"] >= 0.05
                        else "bearish" if score["compound"] <= -0.05
                        else "neutral"
                    ),
                })
            if items:
                items.sort(key=lambda x: abs(x["sentiment"]), reverse=True)
                print(f"  News source: {feed.feed.get('title', feed_url)}")
                return items[:10]
        except Exception as e:
            print(f"  WARNING: RSS feed {feed_url} failed — {e}")
    print("  WARNING: All crypto news RSS feeds failed.")
    return []


def _yahoo_get(url: str, timeout: int = 15) -> requests.Response:
    """GET a Yahoo Finance URL; retries once after a 3-s back-off on 429."""
    r = requests.get(url, headers=HEADERS, timeout=timeout)
    if r.status_code == 429:
        print("  WARNING: Yahoo 429 — waiting 3 s before retry.")
        time.sleep(3)
        r = requests.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    return r


def fetch_stock_losers() -> list[dict]:
    """Top 25 US stock market losers from Yahoo Finance screener."""
    r = _yahoo_get(YAHOO_LOSERS_URL, timeout=15)
    quotes = (
        r.json().get("finance", {}).get("result", [{}])[0].get("quotes", [])
    )
    return [
        {
            "symbol": q.get("symbol"),
            "name": q.get("shortName") or q.get("longName"),
            "price_usd": q.get("regularMarketPrice"),
            "change_pct": q.get("regularMarketChangePercent"),
            "change_usd": q.get("regularMarketChange"),
            "volume": q.get("regularMarketVolume"),
            "avg_volume_3m": q.get("averageDailyVolume3Month"),
            "market_cap_usd": q.get("marketCap"),
            "pe_ratio": q.get("trailingPE"),
            "52w_high": q.get("fiftyTwoWeekHigh"),
            "52w_low": q.get("fiftyTwoWeekLow"),
            "sector": q.get("sector"),
            "industry": q.get("industry"),
        }
        for q in quotes
        if q.get("regularMarketChangePercent") is not None
        and q.get("regularMarketChangePercent") < 0
    ]


def fetch_market_context() -> dict:
    """Fetch SPY, VIX, and sector ETF performance for macro regime detection."""
    context = {}
    for ticker, label in SECTOR_TICKERS.items():
        try:
            time.sleep(YAHOO_DELAY_SEC)          # rate-limit guard between calls
            url = YAHOO_QUOTE_URL.format(ticker=ticker)
            r = _yahoo_get(url, timeout=10)
            chart = r.json().get("chart", {}).get("result", [{}])[0]
            meta = chart.get("meta", {})
            closes = chart.get("indicators", {}).get("quote", [{}])[0].get("close", [])
            # Filter out None values
            closes = [c for c in closes if c is not None]
            if len(closes) >= 2:
                change_pct = ((closes[-1] - closes[-2]) / closes[-2]) * 100
                week_change_pct = ((closes[-1] - closes[0]) / closes[0]) * 100
            else:
                change_pct = None
                week_change_pct = None
            context[ticker] = {
                "label": label,
                "price": meta.get("regularMarketPrice"),
                "change_1d_pct": round(change_pct, 2) if change_pct is not None else None,
                "change_5d_pct": round(week_change_pct, 2) if week_change_pct is not None else None,
            }
        except Exception as e:
            print(f"  WARNING: Market context fetch failed for {ticker} — {e}")
    return context


def _derive_market_regime(context: dict, fear_greed: dict) -> str:
    """Derive a simple market regime label from VIX + SPY + Fear&Greed."""
    vix = context.get("^VIX", {}).get("price")
    spy_1d = context.get("SPY", {}).get("change_1d_pct")
    spy_5d = context.get("SPY", {}).get("change_5d_pct")
    fg = fear_greed.get("value")

    regime_signals = []
    if vix is not None:
        if vix > 30:
            regime_signals.append("HIGH FEAR (VIX>30)")
        elif vix > 20:
            regime_signals.append("ELEVATED FEAR (VIX 20-30)")
        else:
            regime_signals.append("LOW FEAR (VIX<20)")

    if spy_5d is not None:
        if spy_5d < -3:
            regime_signals.append("MARKET DOWNTREND (SPY -5d)")
        elif spy_5d > 2:
            regime_signals.append("MARKET UPTREND (SPY +5d)")
        else:
            regime_signals.append("MARKET SIDEWAYS (SPY flat 5d)")

    if fg is not None:
        if fg <= 25:
            regime_signals.append("EXTREME FEAR sentiment")
        elif fg <= 44:
            regime_signals.append("FEAR sentiment")
        elif fg <= 55:
            regime_signals.append("NEUTRAL sentiment")
        elif fg <= 75:
            regime_signals.append("GREED sentiment")
        else:
            regime_signals.append("EXTREME GREED sentiment")

    return " | ".join(regime_signals) if regime_signals else "UNKNOWN"


# ── Claude analysis ──────────────────────────────────────────────────────────

def analyze_with_claude(
    crypto_losers: list[dict],
    stock_losers: list[dict],
    crypto_global: dict,
    fear_greed: dict,
    crypto_news: list[dict],
    market_context: dict,
) -> str:
    """Deep analysis using Claude with extended thinking and all enriched data."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    today = datetime.now().strftime("%B %d, %Y")
    regime = _derive_market_regime(market_context, fear_greed)

    # Format sector performance table
    sector_lines = []
    for ticker, data in market_context.items():
        label = data.get("label", ticker)
        price = data.get("price", "N/A")
        d1 = data.get("change_1d_pct")
        d5 = data.get("change_5d_pct")
        d1_str = f"{d1:+.2f}%" if d1 is not None else "N/A"
        d5_str = f"{d5:+.2f}%" if d5 is not None else "N/A"
        sector_lines.append(f"  {ticker:6s} ({label:20s}): {price:>10}  1d: {d1_str:>8}  5d: {d5_str:>8}")
    sector_table = "\n".join(sector_lines)

    # Format news
    news_lines = [
        f"  [{n.get('source','?')}] {n.get('title','')} | coins: {', '.join(n.get('currencies',[]) or ['general'])}"
        for n in crypto_news[:8]
    ]
    news_text = "\n".join(news_lines) if news_lines else "  No headlines available."

    prompt = f"""Today is {today}.

You are a professional investment analyst applying a rigorous framework combining:
- Macro regime analysis (top-down: market environment before individual picks)
- Technical context (is this a healthy dip or structural breakdown?)
- Fundamental quality filter (market cap, volume, sector, valuation)
- News catalyst awareness (is the drop news-driven or sector rotation?)
- Risk/reward discipline (mean reversion potential vs continued decline)

━━━ MACRO & MARKET ENVIRONMENT ━━━

Current Regime: {regime}

Crypto Fear & Greed Index: {fear_greed.get('value', 'N/A')} / 100 — {fear_greed.get('classification', 'N/A')}

Global Crypto Market:
  Total Market Cap: ${crypto_global.get('total_market_cap_usd', 0):,.0f}
  24h Market Cap Change: {crypto_global.get('market_cap_change_24h_pct', 'N/A')}%
  BTC Dominance: {crypto_global.get('btc_dominance_pct', 'N/A')}%
  ETH Dominance: {crypto_global.get('eth_dominance_pct', 'N/A')}%

US Market & Sector Performance (1d / 5d):
{sector_table}

━━━ CRYPTO NEWS CATALYSTS (last 10 hot headlines) ━━━
{news_text}

━━━ CRYPTO TOP LOSERS (CoinGecko, 24h) ━━━
{json.dumps(crypto_losers, indent=2)}

━━━ US STOCK TOP LOSERS (Yahoo Finance, today) ━━━
{json.dumps(stock_losers, indent=2)}

━━━ YOUR TASK ━━━

Using the FULL context above — macro regime, fear/greed, sector rotation, news catalysts, and loser data — provide TWO deeply-reasoned investment suggestions (one crypto, one stock).

For each pick, apply this analysis framework:

1. MACRO FIT: Does the current market regime support dip-buying? (VIX level, SPY trend, Fear/Greed)
2. CATALYST CHECK: Is today's drop news-driven (avoid) or sector/macro rotation (potential opportunity)?
3. QUALITY FILTER: Market cap rank, volume vs average (unusual selling = institutional exit risk), ATH distance
4. TECHNICAL SIGNAL: Where is price relative to 52w range? Is this a support level or a falling knife?
5. RECOVERY THESIS: Specific reason this asset recovers (not just "it dropped"). What is the catalyst?
6. RISK SIZING: Suggested position sizing context (conviction level: low/medium/high)

Format your response with these sections:

## Market Regime Summary
One paragraph: what does today's macro environment say about dip-buying risk in crypto and stocks?

---

## Best Crypto Pick
**[SYMBOL] — [Name]** | Price: $X | Drop: X%
- Macro Fit: ...
- Catalyst Check: ...
- Quality Filter: ...
- Technical Signal: ...
- Recovery Thesis: ...
- Conviction: Low / Medium / High
- Entry Zone: $X–$X | Stop: $X | Target: $X

## Crypto Risk Factors
Bullet list of 3–5 specific risks.

---

## Best Stock Pick
**[TICKER] — [Company]** | Price: $X | Drop: X% | Sector: X
- Macro Fit: ...
- Catalyst Check: ...
- Quality Filter: ...
- Technical Signal: ...
- Recovery Thesis: ...
- Conviction: Low / Medium / High
- Entry Zone: $X–$X | Stop: $X | Target: $X

## Stock Risk Factors
Bullet list of 3–5 specific risks.

---

## CONCLUSION: BEST BUY TODAY
Compare your crypto pick and stock pick head-to-head and declare ONE winner — the single best opportunity to buy right now for maximum profit potential.

**Winner: [SYMBOL] — [Name/Company]**

Undervaluation case (be specific with numbers):
- Current price vs fair value estimate: $X vs $X (X% undervalued)
- Key undervaluation metric: [ATH distance % / P/E vs sector avg / market cap vs peers]
- Catalyst that will close the gap: [specific event or condition]

Profit potential:
- Conservative target: $X (+X% from current, timeframe: X weeks/months)
- Optimistic target: $X (+X% from current, timeframe: X months)
- Risk/Reward ratio: X:1

Why this beats the other pick today:
- One concrete reason this has better upside than the alternative

Action: BUY between $X–$X | Stop at $X | Take profit at $X

---

## Disclaimer
Standard investment disclaimer noting this is not financial advice. One sentence.

Be direct, specific, and data-driven. No generic filler."""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=3500,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    return "\n".join(b.text for b in response.content if b.type == "text")


# ── Main entry point ─────────────────────────────────────────────────────────

def run_daily_suggestion():
    """Fetch all data, run deep analysis, print and save report."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{'='*65}")
    print(f"  Daily Investment Suggestion Bot (Deep Analysis) — {timestamp}")
    print(f"{'='*65}\n")

    # ── Crypto data ──
    print("Fetching crypto top losers...")
    crypto_losers = []
    try:
        crypto_losers = fetch_crypto_losers()
        print(f"  {len(crypto_losers)} crypto losers found.")
    except requests.RequestException as e:
        print(f"  WARNING: {e}")

    print("Fetching global crypto market data...")
    crypto_global = fetch_crypto_global()
    if crypto_global:
        print(f"  BTC dominance: {crypto_global.get('btc_dominance_pct', '?'):.1f}%")

    print("Fetching Fear & Greed Index...")
    fear_greed = fetch_fear_greed()
    if fear_greed:
        print(f"  Fear & Greed: {fear_greed.get('value')} ({fear_greed.get('classification')})")

    print("Fetching crypto news headlines...")
    crypto_news = fetch_crypto_news()
    print(f"  {len(crypto_news)} headlines fetched.")

    # ── Stock data ──
    print("Fetching stock top losers...")
    stock_losers = []
    try:
        stock_losers = fetch_stock_losers()
        print(f"  {len(stock_losers)} stock losers found.")
    except requests.RequestException as e:
        print(f"  WARNING: {e}")

    print("Fetching market context (SPY, VIX, sectors)...")
    market_context = fetch_market_context()
    vix = market_context.get("^VIX", {}).get("price")
    spy_1d = market_context.get("SPY", {}).get("change_1d_pct")
    if vix:
        print(f"  VIX: {vix:.2f} | SPY 1d: {spy_1d:+.2f}%")

    if not crypto_losers and not stock_losers:
        print("\nNo loser data available. Skipping analysis.")
        return

    print("\nRunning deep analysis with Claude (extended thinking)...\n")
    try:
        suggestion = analyze_with_claude(
            crypto_losers, stock_losers,
            crypto_global, fear_greed, crypto_news, market_context,
        )
    except anthropic.APIError as e:
        print(f"ERROR: Claude API call failed — {e}")
        return

    print(suggestion)

    # ── Save report ──
    log_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(log_dir, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_dir, f"suggestion_{date_str}.txt")

    with open(log_file, "w") as f:
        f.write(f"Daily Investment Suggestion (Deep Analysis) — {timestamp}\n")
        f.write("=" * 65 + "\n\n")
        f.write(f"Market Regime: {_derive_market_regime(market_context, fear_greed)}\n")
        f.write(f"Fear & Greed: {fear_greed.get('value','?')} ({fear_greed.get('classification','?')})\n\n")
        f.write(suggestion)
        f.write("\n\n--- Raw Data ---\n")
        f.write(json.dumps({
            "crypto_losers": crypto_losers,
            "stock_losers": stock_losers,
            "crypto_global": crypto_global,
            "fear_greed": fear_greed,
            "crypto_news": crypto_news,
            "market_context": market_context,
        }, indent=2))

    print(f"\n[Saved to {log_file}]")


if __name__ == "__main__":
    run_daily_suggestion()
