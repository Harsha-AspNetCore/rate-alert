# Currency Rate Alert

A Python script that checks one US dollar exchange rate from Frankfurter, and emails an alert when the rate crosses your target, or moves more than a set percent in one working day. It remembers its last alert, so it never sends the same one twice.

## Setup

1. Install [uv](https://docs.astral.sh/uv/) and [Mailpit](https://mailpit.axllent.org/).
2. In this folder, run `uv sync`.
3. Copy `.env.example` to `.env`, then set `CURRENCY`, `TARGET` and `MOVE_PERCENT`.

## Run

Start Mailpit, then run:

```
uv run main.py
```

Every run is written to `alert.log`, and the last alert is kept in `alert_state.json`. A Task Scheduler task runs it every hour.

## Data

Exchange rates by [Frankfurter](https://frankfurter.dev/), from the European Central Bank.
