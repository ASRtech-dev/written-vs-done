"""The baseline: a keyword and number search without AI. If the AI does not beat this, it is not worth its cost."""
from __future__ import annotations

import re

from .procedures import Procedure, Rule

WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
NUMBER = r"(\d+(?:[.,]\d+)?|" + "|".join(WORDS) + r")"
UNITS = {"hours": r"(hours?)", "days": r"((?:working )?days?|weeks?|months?)", "working days": r"((?:working )?days?|weeks?)"}
IGNORE = set("what which when where many much long take took customer before after until with that from this have were does".split())


def _number(text: str) -> float:
    return float(WORDS.index(text.lower())) if text.lower() in WORDS else float(text.replace(",", "."))


def _keywords(text: str) -> set[str]:
    return {word[:5] for word in re.findall(r"[a-z]{4,}", text.lower()) if word not in IGNORE}


def _closest(matches: list[re.Match], note: str, rule: Rule) -> re.Match | None:
    """When a note has several numbers, take the one with most words of the question around it."""
    wanted = _keywords(rule.ask)
    return max(matches, default=None, key=lambda m: len(wanted & _keywords(note[max(0, m.start() - 60): m.end() + 60])))


def read_note(rule: Rule, note: str) -> dict | None:
    if rule.type == "choice":
        found = _keywords(note)
        scores = {key: len(found & _keywords(f"{key} {text}")) for key, text in rule.options.items()}
        best = max(scores, key=scores.get)
        return {"choice": best, "quote": note} if scores[best] else None
    pattern = {
        "money": rf"(?:€\s?)?\b{NUMBER}\s?(?:€|EUR\b|euros?\b)?",
        "percent": rf"\b{NUMBER}\s?(?:%|percent)",
        "count": rf"\b{NUMBER}\s+(?:\w+\s+)?{rule.unit.rstrip('s')}\w*",
        "time": rf"\b{NUMBER}\s+{UNITS.get(rule.unit, '')}",
    }[rule.type]
    matches = list(re.finditer(pattern, note, re.I))
    if rule.type == "money":
        matches = [m for m in matches if re.search(r"€|EUR|euro", m.group(0), re.I)]
    match = _closest(matches, note, rule)
    if not match:
        return None
    return {"amount": _number(match.group(1)), "unit": match.group(2) if rule.type == "time" else rule.unit, "quote": match.group(0)}


def read_all(procedures: list[Procedure], tickets: list[dict]) -> list[dict]:
    rules = {p.id: p.rules for p in procedures}
    readings = []
    for ticket in tickets:
        for rule in rules[ticket["procedure"]]:
            reading = read_note(rule, ticket["note"])
            if reading:
                readings.append({"ticket": ticket["id"], "rule": rule.id, "exception": False, **reading})
    return readings
