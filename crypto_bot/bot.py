"""
Daily Investment Suggestion Bot
Fetches top losers from crypto (CoinGecko) and stock market (Yahoo Finance)
and uses Claude to suggest the best opportunity in each category.
"""

import os
import json
import requests
import anthropic
from datetime import datetime


COINGECKO_URL = (
    "https://api.coingecko.com/api/v3/coins/markets"
    "?vs_currency=usd"
    "&order=price_change_percentage_24h_asc"
    "&per_page=20"
    "&page=1"
    "&sparkline=false"
    "&price_change_percentage=24h"
)

YAHOO_LOSERS_URL = (
    "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved"
    "?formatted=false&lang=en-US&region=US&scrIds=day_losers&start=0&count=25"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


def fetch_crypto_losers() -> list[dict]:
    """Fetch top 20 crypto losers from CoinGecko (sorted by 24h % change ascending)."""
    response = requests.get(COINGECKO_URL, headers=HEADERS, timeout=15)
    response.raise_for_status()
    coins = response.json()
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
        for c in coins
        if c.get("price_change_percentage_24h") is not None
        and c.get("price_change_percentage_24h") < 0
    ]


def fetch_stock_losers() -> list[dict]:
    """Fetch top 25 US stock market losers from Yahoo Finance screener."""
    response = requests.get(YAHOO_LOSERS_URL, headers=HEADERS, timeout=15)
    response.raise_for_status()
    data = response.json()

    quotes = (
        data.get("finance", {})
        .get("result", [{}])[0]
        .get("quotes", [])
    )
    return [
        {
            "symbol": q.get("symbol"),
            "name": q.get("shortName") or q.get("longName"),
            "price_usd": q.get("regularMarketPrice"),
            "change_pct": q.get("regularMarketChangePercent"),
            "change_usd": q.get("regularMarketChange"),
            "volume": q.get("regularMarketVolume"),
            "avg_volume": q.get("averageDailyVolume3Month"),
            "market_cap_usd": q.get("marketCap"),
            "pe_ratio": q.get("trailingPE"),
            "52w_high": q.get("fiftyTwoWeekHigh"),
            "52w_low": q.get("fiftyTwoWeekLow"),
            "sector": q.get("sector"),
        }
        for q in quotes
        if q.get("regularMarketChangePercent") is not None
        and q.get("regularMarketChangePercent") < 0
    ]


def analyze_with_claude(crypto_losers: list[dict], stock_losers: list[dict]) -> str:
    """Send both losers datasets to Claude for combined investment suggestions."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    today = datetime.now().strftime("%B %d, %Y")

    prompt = f"""Today is {today}. Below are the top losers from both the crypto market and the US stock market.

=== CRYPTO TOP LOSERS (CoinGecko, 24h) ===
{json.dumps(crypto_losers, indent=2)}

=== STOCK MARKET TOP LOSERS (Yahoo Finance, today) ===
{json.dumps(stock_losers, indent=2)}

Please analyze both datasets and provide TWO investment suggestions — one for crypto and one for stocks.

Format your response with these sections:

## Crypto Market Overview
Brief summary of the crypto losers landscape today.

## Best Crypto Pick
Name the coin, current price, and % drop. Explain why it stands out (consider: market cap rank, volume vs avg, distance from ATH, dip magnitude, recovery potential).

## Crypto Risk Factors
Key risks for this pick.

---

## Stock Market Overview
Brief summary of the stock losers landscape today.

## Best Stock Pick
Name the stock (ticker + company), current price, and % drop. Explain why it stands out (consider: market cap, sector, P/E ratio, volume vs average, 52-week range position).

## Stock Risk Factors
Key risks for this pick.

---

## Disclaimer
Standard investment disclaimer.

Be concise and direct. No fluff."""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=1500,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    return "\n".join(b.text for b in response.content if b.type == "text")


def run_daily_suggestion():
    """Main entry point: fetch crypto + stock losers, analyze, print and save."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n{'='*60}")
    print(f"  Daily Investment Suggestion Bot — {timestamp}")
    print(f"{'='*60}\n")

    # --- Crypto ---
    print("Fetching crypto top losers from CoinGecko...")
    crypto_losers = []
    try:
        crypto_losers = fetch_crypto_losers()
        print(f"  Found {len(crypto_losers)} crypto losers.")
    except requests.RequestException as e:
        print(f"  WARNING: Crypto fetch failed — {e}")

    # --- Stocks ---
    print("Fetching stock top losers from Yahoo Finance...")
    stock_losers = []
    try:
        stock_losers = fetch_stock_losers()
        print(f"  Found {len(stock_losers)} stock losers.")
    except requests.RequestException as e:
        print(f"  WARNING: Stock fetch failed — {e}")

    if not crypto_losers and not stock_losers:
        print("No data available. Skipping analysis.")
        return

    print("\nSending data to Claude for analysis...\n")
    try:
        suggestion = analyze_with_claude(crypto_losers, stock_losers)
    except anthropic.APIError as e:
        print(f"ERROR: Claude API call failed — {e}")
        return

    print(suggestion)

    # Save to file
    log_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(log_dir, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_dir, f"suggestion_{date_str}.txt")
    with open(log_file, "w") as f:
        f.write(f"Daily Investment Suggestion — {timestamp}\n")
        f.write("=" * 60 + "\n\n")
        f.write(suggestion)
        f.write("\n\n--- Raw Crypto Losers ---\n")
        f.write(json.dumps(crypto_losers, indent=2))
        f.write("\n\n--- Raw Stock Losers ---\n")
        f.write(json.dumps(stock_losers, indent=2))

    print(f"\n[Saved to {log_file}]")


if __name__ == "__main__":
    run_daily_suggestion()
