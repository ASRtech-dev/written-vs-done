"""Compares what was done with what is written. Values are worked out here; the pattern is SQL (see sql/findings.sql)."""
from __future__ import annotations

import sqlite3
from collections import Counter

from .procedures import ROOT, Procedure, Rule
from .readings import follows, to_value

NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def build_database(procedures: list[Procedure], tickets: list[dict], readings: list[dict], path: str = ":memory:") -> sqlite3.Connection:
    db = sqlite3.connect(path, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
    db.executescript((ROOT / "sql" / "findings.sql").read_text(encoding="utf-8"))
    rules = {rule.id: rule for p in procedures for rule in p.rules}
    db.executemany("INSERT INTO procedures VALUES (?,?,?,?,?)", [(p.id, p.title, p.owner, p.version, p.reviewed) for p in procedures])
    db.executemany("INSERT INTO rules VALUES (?,?,?)", [(rule.id, p.id, rule.text) for p in procedures for rule in p.rules])
    db.executemany("INSERT INTO tickets VALUES (:id,:procedure,:agent,:closed,:note)", tickets)
    for reading in readings:
        rule = rules[reading["rule"]]
        value = to_value(rule, reading)
        if value is None:
            continue
        result = "follows" if follows(rule, value) else "exception" if reading.get("exception") else "differs"
        db.execute("INSERT INTO readings VALUES (?,?,?,?,?)", (reading["ticket"], rule.id, str(value), result, reading.get("quote", "")))
    db.commit()
    return db


def say(rule: Rule, value: float | str) -> str:
    """What was done, in a few words: €35, 9 working days, one photo."""
    if rule.type == "choice":
        return rule.short.get(value) or rule.instead.get(value) or rule.options[value]
    number = f"{float(value):g}"
    if rule.type == "money":
        return rule.text.replace(f"{float(rule.value):g}", number) if f"{float(rule.value):g}" in rule.text else f"€{number}"
    if rule.type == "percent":
        return f"{number}%"
    unit = rule.unit[:-1] if float(value) == 1 else rule.unit
    if rule.type == "count":
        extra = rule.text.split()[1:-1]  # "two identity questions" keeps "identity"
        word = NUMBERS[int(value)] if float(value).is_integer() and value <= 10 else number
        return " ".join([word, *extra, unit])
    return f"{number} {unit}"


def suggest(rule: Rule, values: list[float | str]) -> float | str:
    """What the text could say so that it matches the work. A person can change it before publishing."""
    return max(values) if rule.type != "choice" and rule.must == "at most" else Counter(values).most_common(1)[0][0]


def correct(rule: Rule, value: float | str, body: str) -> tuple[str | None, str | None]:
    """The new words and the new text. A choice without a wording has none: the owner has to write it."""
    words = rule.instead.get(value) if rule.type == "choice" else say(rule, value)
    return (words, body.replace(rule.text, words, 1)) if words else (None, None)


def findings(db: sqlite3.Connection, procedures: list[Procedure]) -> list[dict]:
    rules = {rule.id: (p, rule) for p in procedures for rule in p.rules}
    result = []
    for row in db.execute("SELECT * FROM findings"):
        procedure, rule = rules[row["rule"]]
        cases = [dict(case) for case in db.execute(
            "SELECT t.id, t.agent, t.closed, t.note, r.quote, r.value, r.result FROM readings r JOIN tickets t ON t.id = r.ticket WHERE r.rule = ? ORDER BY t.closed", (rule.id,))]
        values = [case["value"] if rule.type == "choice" else float(case["value"]) for case in cases if case["result"] == "differs"]
        usual = suggest(rule, values)
        words, new_body = correct(rule, usual, procedure.body)
        result.append({**dict(row), "body": procedure.body, "ask": rule.ask, "must": rule.must, "cases": cases,
                       "done": say(rule, usual), "suggested": words, "new_body": new_body})
    return result
