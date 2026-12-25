"""A reading is what one ticket says about one rule. Turning it into a comparable number is code, not AI."""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from .procedures import Rule

DAYS = {"day": 1.0, "week": 7.0, "month": 30.0}


def working_days(start: date, end: date) -> int:
    """Weekdays after the start day, up to and including the end day."""
    return sum((start + timedelta(days=n)).weekday() < 5 for n in range(1, (end - start).days + 1))


def _moment(text: str) -> datetime:
    return datetime.fromisoformat(text.strip().replace("Z", "")).replace(tzinfo=None)


def _number(value: object) -> float | None:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def to_value(rule: Rule, reading: dict) -> float | str | None:
    """The reading in the unit of the rule, or None when it does not answer the question."""
    if rule.type == "choice":
        choice = reading.get("choice")
        return choice if choice in rule.options else None
    if rule.type != "time":
        return _number(reading.get("amount"))

    if reading.get("start") and reading.get("end"):
        try:
            start, end = _moment(reading["start"]), _moment(reading["end"])
        except ValueError:
            return None
        if end < start:
            return None
        if rule.unit == "hours":
            return round((end - start).total_seconds() / 3600, 1)
        return float(working_days(start.date(), end.date()) if rule.unit == "working days" else (end.date() - start.date()).days)

    amount, unit = _number(reading.get("amount")), (reading.get("unit") or rule.unit).lower().strip()
    if amount is None:
        return None
    if unit.startswith(("working", "business", "weekday")):
        return amount * 24 if rule.unit == "hours" else amount
    if unit.startswith("minute"):
        amount, unit = amount / 60, "hours"
    if unit.startswith("hour"):
        return amount if rule.unit == "hours" else amount / 24
    size = DAYS.get(unit.rstrip("s"))
    if size is None:
        return None
    days = amount * size
    if rule.unit == "hours":
        return days * 24
    # "Eight days" for a rule in working days: weekends do not count.
    return round(days * 5 / 7) if rule.unit == "working days" and days > 5 else days


def follows(rule: Rule, value: float | str) -> bool:
    if rule.type == "choice" or rule.must == "exactly":
        return value == rule.value
    return value <= rule.value if rule.must == "at most" else value >= rule.value


def normal(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def quote_is_real(reading: dict, note: str) -> bool:
    """An AI reading only counts when its quote is really in the ticket."""
    quote = normal(reading.get("quote") or "")
    return bool(quote) and quote in normal(note)


def save(path: Path, readings: list[dict], about: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps({"about": about}, ensure_ascii=False)] + [json.dumps(r, ensure_ascii=False) for r in readings]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def load(path: Path) -> tuple[list[dict], dict]:
    first, *rest = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return rest, first["about"]
