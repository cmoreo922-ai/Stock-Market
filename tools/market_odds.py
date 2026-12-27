#!/usr/bin/env python3
"""Historical odds for the US stock market, from 1871 to the latest month.

Answers "how often did stocks make money from a starting point like this?"
using Robert Shiller's monthly S&P 500 series (price, dividends, inflation,
10-year Treasury yield, CAPE), as republished at github.com/datasets.

Usage:
  python market_odds.py today           # odds from today's starting point
  python market_odds.py bears           # every 20%+ fall since 1871
  python market_odds.py score           # was the model any good? (backtest)
  python market_odds.py today --refresh # ignore the cached copy

Method: a month is "like today" if its CAPE is in the same third of all
earlier readings and the index is on the same side of its 10-month average.
Odds from those months are pulled toward the all-history average, because
the look-alike months overlap and come from only a few separate episodes.

Prices are monthly averages, so falls look smaller here than on daily closes
(2020 does not reach -20%). Returns include dividends but not taxes or fees.
Standard library only. The download is cached next to this script for a day.
"""

import argparse
import csv
import io
import sys
import time
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
CACHE = Path(__file__).resolve().parent / ".market_cache" / "sp500_monthly.csv"
CACHE_TTL_SECONDS = 24 * 3600
FIRST = 120       # CAPE needs ten years of earnings, so signals start in 1881
SHRINK = 60       # months of all-history average mixed into every estimate


def load_text(refresh=False):
    fresh = CACHE.exists() and time.time() - CACHE.stat().st_mtime < CACHE_TTL_SECONDS
    if fresh and not refresh:
        return CACHE.read_text()
    try:
        with urllib.request.urlopen(URL, timeout=30) as resp:
            text = resp.read().decode("utf-8")
        parse(text)  # never cache something unreadable
    except (OSError, ValueError, KeyError) as exc:
        if CACHE.exists():
            age = (time.time() - CACHE.stat().st_mtime) / 86400
            print(f"(Download failed: {exc}. Using a copy {age:.0f} days old.)",
                  file=sys.stderr)
            return CACHE.read_text()
        sys.exit(f"Could not download market history from {URL}\n({exc})")
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(text)
    return text


class History:
    def __init__(self, rows):
        num = lambda s: float(s) if s else None
        self.month = [r["Date"][:7] for r in rows]
        self.price = [float(r["SP500"]) for r in rows]
        self.cpi = [float(r["Consumer Price Index"]) for r in rows]
        self.bond = [num(r["Long Interest Rate"]) for r in rows]
        self.cape = [num(r["PE10"]) for r in rows]
        self.n = len(rows)
        # Growth of $1 with dividends. Recent dividends lag; carry the last one.
        self.total, div = [1.0], float(rows[0]["Dividend"])
        for i in range(1, self.n):
            div = num(rows[i]["Dividend"]) or div
            self.total.append(
                self.total[-1] * (self.price[i] + div / 12) / self.price[i - 1])
        self.real = [t / c for t, c in zip(self.total, self.cpi)]

    def uptrend(self, i):
        return self.price[i] >= sum(self.price[i - 9:i + 1]) / 10

    def cape_cuts(self, end):
        """Boundaries of the lower and upper third of CAPE before `end`."""
        q = sorted(self.cape[FIRST:end])
        return q[len(q) // 3], q[2 * len(q) // 3]


def parse(text):
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r["SP500"]]
    if len(rows) < 1000:
        raise ValueError("file is too short to be the full history")
    return History(rows)


def third(cape, cuts):
    return sum(cape > c for c in cuts)


def odds(h, i, months, won):
    """Odds at month i using only outcomes already known by then.

    Returns (base rate, blended odds, look-alike count, look-alike rate).
    """
    past = range(FIRST, i - months + 1)
    cuts = h.cape_cuts(i)
    state = (third(h.cape[i], cuts), h.uptrend(i))
    hits = [won(j, months) for j in past]
    alike = [w for j, w in zip(past, hits)
             if (third(h.cape[j], cuts), h.uptrend(j)) == state]
    base = sum(hits) / len(hits)
    blended = (sum(alike) + SHRINK * base) / (len(alike) + SHRINK)
    return base, blended, len(alike), sum(alike) / len(alike) if alike else None


def cmd_today(h):
    i = h.n - 1
    average = sum(h.price[i - 9:i + 1]) / 10
    peak = max(h.price)
    cuts = h.cape_cuts(i)
    rank = sum(c < h.cape[i] for c in h.cape[FIRST:i]) / (i - FIRST)
    print(f"Starting point: {h.month[i]} (monthly average, may be a part month)")
    print(f"  S&P 500 {h.price[i]:,.0f}, {h.price[i] / peak - 1:+.1%} from its highest month")
    print(f"  CAPE {h.cape[i]:.1f}: pricier than {rank:.0%} of months since 1881")
    print(f"  {h.price[i] / average - 1:+.1%} vs its 10-month average "
          f"({'uptrend' if h.uptrend(i) else 'downtrend'})")
    print(f"  10-year Treasury yield {h.bond[i]:.2f}%\n")

    tests = [
        ("Makes money", lambda j, m: h.total[j + m] > h.total[j]),
        ("Beats inflation", lambda j, m: h.real[j + m] > h.real[j]),
        ("Beats 10-yr Treasury yield", lambda j, m:
            h.total[j + m] / h.total[j] > (1 + h.bond[j] / 100) ** (m / 12)),
    ]
    print(f"{'Odds that the S&P 500...':<28}{'Horizon':>8}{'All history':>13}"
          f"{'From here':>11}{'Raw look-alikes':>22}")
    for label, won in tests:
        for years in (1, 3, 5, 10):
            base, blend, count, raw = odds(h, i, years * 12, won)
            seen = f"{raw:.0%} of {count} months" if count else "none"
            print(f"{label:<28}{years:>6} yr{base:>13.0%}{blend:>11.0%}{seen:>22}")

    months = [j for j in range(FIRST, i - 11)
              if (third(h.cape[j], cuts), h.uptrend(j)) ==
              (third(h.cape[i], cuts), h.uptrend(i))]
    year = sorted(h.total[j + 12] / h.total[j] - 1 for j in months)
    if year:
        pick = lambda q: year[int(q * (len(year) - 1))]
        print(f"\nOne-year range from look-alike months: bad (1 in 10) {pick(.1):+.0%}, "
              f"middle {pick(.5):+.0%}, good (1 in 10) {pick(.9):+.0%}, worst {year[0]:+.0%}")
    level = h.cape[i] - 3
    pricey = [j for j in range(FIRST, i - 119) if h.cape[j] >= level]
    if pricey:
        real = sorted((h.real[j + 120] / h.real[j]) ** 0.1 - 1 for j in pricey)
        print(f"At a CAPE of {level:.0f} or more, the next 10 years returned "
              f"{real[0]:+.1%} to {real[-1]:+.1%} a year after inflation\n"
              f"  ({len(real)} starting months, {h.month[pricey[0]]} to {h.month[pricey[-1]]}).")
    if abs(h.price[i] / average - 1) < 0.02:
        print("Trend is within 2% of flipping, so treat that signal as neutral.")


def drawdowns(h, series, depth=0.20):
    """Falls of `depth` or more, each measured peak to regained peak."""
    out, peak, low = [], 0, 0
    for i in range(1, h.n):
        if series[i] >= series[peak]:
            if low > peak and series[low] / series[peak] - 1 <= -depth:
                out.append((peak, low, i))
            peak = low = i
        elif low == peak or series[i] < series[low]:
            low = i
    if low > peak and series[low] / series[peak] - 1 <= -depth:
        out.append((peak, low, None))
    return out


def cmd_bears(h):
    for title, series in (("Price only", h.price),
                          ("With dividends", h.total),
                          ("With dividends, after inflation", h.real)):
        print(f"\n{title}: falls of 20%+ (monthly averages)")
        print(f"{'Peak':<10}{'Low':<10}{'Fall':>7}{'Back to even':>15}{'Years':>7}")
        for peak, low, back in drawdowns(h, series):
            when = h.month[back] if back else "not yet"
            years = f"{((back or h.n - 1) - peak) / 12:.1f}"
            print(f"{h.month[peak]:<10}{h.month[low]:<10}"
                  f"{series[low] / series[peak] - 1:>7.0%}{when:>15}{years:>7}")


def cmd_score(h):
    print("Replay since 1920: each month's forecast uses only what was known then.")
    print("Brier score: 0 is perfect, 0.25 is a coin flip.\n")
    print(f"{'Will stocks make money over':<30}{'Coin':>7}{'All history':>13}{'This model':>12}")
    won = lambda j, m: h.total[j + m] > h.total[j]
    start = h.month.index("1920-01")
    for years in (1, 5, 10):
        m, base_err, model_err, count = years * 12, 0.0, 0.0, 0
        for i in range(start, h.n - m):
            base, blend, _, _ = odds(h, i, m, won)
            actual = won(i, m)
            base_err += (base - actual) ** 2
            model_err += (blend - actual) ** 2
            count += 1
        print(f"{f'{years} year' + 's' * (years > 1):<30}{0.25:>7.3f}"
              f"{base_err / count:>13.3f}{model_err / count:>12.3f}")
    print("\nReading it: knowing the long-run odds helps a lot. Adding price level and\n"
          "trend barely improves up-or-down calls, so distrust any big shift in odds.")


def main():
    parser = argparse.ArgumentParser(
        description="Historical odds for the US stock market since 1871.")
    parser.add_argument("command", choices=["today", "bears", "score"])
    parser.add_argument("--refresh", action="store_true", help="download again")
    args = parser.parse_args()
    history = parse(load_text(args.refresh))
    {"today": cmd_today, "bears": cmd_bears, "score": cmd_score}[args.command](history)


if __name__ == "__main__":
    main()
