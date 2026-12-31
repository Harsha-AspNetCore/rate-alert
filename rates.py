"""US dollar exchange rates from Frankfurter, with their daily changes."""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

import requests

RATES_URL = "https://api.frankfurter.dev/v2/rates"
BASE = "USD"
CURRENCIES = ["EUR", "GBP", "CAD", "JPY"]
TIMEOUT = 10
RISE = "\u2191"
FALL = "\u2193"
FLAT = "\u2192"


@dataclass
class Rate:
    """One currency's rate for one US dollar, and how it changed."""

    currency: str
    value: Decimal
    change: Decimal
    arrow: str


def fetch_rates(day: date | None = None) -> tuple[date, dict[str, Decimal]]:
    """Returns the date and the rates of one day, or of the latest day."""
    params = {"base": BASE, "quotes": ",".join(CURRENCIES), "providers": "ecb"}
    if day is not None:
        params["date"] = day.isoformat()
    response = requests.get(RATES_URL, params=params, timeout=TIMEOUT)
    response.raise_for_status()
    rows = response.json(parse_float=Decimal)
    rates = {row["quote"]: row["rate"] for row in rows}
    return date.fromisoformat(rows[0]["date"]), rates


def previous_working_day(day: date) -> date:
    """Returns the weekday before this date, skipping Saturday and Sunday."""
    day = day - timedelta(days=1)
    while day.weekday() >= 5:
        day = day - timedelta(days=1)
    return day


def arrow_for(change: Decimal) -> str:
    """Returns an arrow that shows which way a rate moved."""
    if change > 0:
        return RISE
    if change < 0:
        return FALL
    return FLAT


def get_rates() -> tuple[date, list[Rate]]:
    """Returns the latest date, and each currency's rate with its change."""
    latest_day, latest = fetch_rates()
    _, previous = fetch_rates(previous_working_day(latest_day))
    rates = []
    for currency in CURRENCIES:
        change = latest[currency] - previous[currency]
        rates.append(Rate(currency, latest[currency], change, arrow_for(change)))
    return latest_day, rates


if __name__ == "__main__":
    day, rates = get_rates()
    print(f"Rates for 1 {BASE} on {day}")
    for rate in rates:
        print(f"  {rate.currency}  {rate.value}  {rate.arrow} {abs(rate.change)}")
