"""Emails an alert when a dollar exchange rate crosses a target or moves a lot."""

import json
import logging
import os
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

from mailer import send_email
from rates import BASE, fetch_rates, previous_working_day

HERE = Path(__file__).parent
STATE_FILE = HERE / "alert_state.json"
LOG_FILE = HERE / "alert.log"
logger = logging.getLogger(__name__)


def setup_logging() -> None:
    """Shows each step on screen and keeps it in the log file too."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
        ],
    )


def crossed(previous: Decimal, latest: Decimal, target: Decimal) -> bool:
    """Returns True when the rate moved from one side of the target to the other."""
    return previous < target <= latest or previous > target >= latest


def percent_change(previous: Decimal, latest: Decimal) -> Decimal:
    """Returns how much the rate changed, in percent of the previous rate."""
    return (latest - previous) / previous * 100


def alert_reason(
    previous: Decimal, latest: Decimal, target: Decimal, move: Decimal
) -> str | None:
    """Returns why an alert is due, or None when the rate is quiet."""
    if crossed(previous, latest, target):
        return f"crossed your target of {target}"
    change = percent_change(previous, latest)
    if abs(change) >= move:
        return f"moved {change:+.2f}% in one day"
    return None


def load_state() -> dict:
    """Returns the saved alert state, or an empty one before the first alert."""
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict) -> None:
    """Saves the alert state, so that later runs know what was sent."""
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def main():
    setup_logging()
    load_dotenv(HERE / ".env")
    currency = os.environ["CURRENCY"]
    target = Decimal(os.environ["TARGET"])
    move = Decimal(os.environ["MOVE_PERCENT"])
    latest_day, latest = fetch_rates()
    previous_day, previous = fetch_rates(previous_working_day(latest_day))
    new_rate, old_rate = latest[currency], previous[currency]
    logger.info(f"{currency}: {new_rate} on {latest_day}, {old_rate} on {previous_day}")
    reason = alert_reason(old_rate, new_rate, target, move)
    if reason is None:
        logger.info("No alert: the rate is quiet")
        return
    state = load_state()
    if state.get("last_alert") == latest_day.isoformat():
        logger.info(f"Already alerted for {latest_day}")
        return
    subject = f"Rate alert: 1 {BASE} = {new_rate} {currency}"
    text = f"The {BASE} to {currency} rate {reason}.\n"
    text += f"It was {old_rate} on {previous_day}, and {new_rate} on {latest_day}.\n"
    send_email(subject, text)
    save_state({"last_alert": latest_day.isoformat(), "reason": reason})
    logger.info(f"Alert sent: the rate {reason}")


if __name__ == "__main__":
    main()
