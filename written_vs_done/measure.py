"""Compares the findings with what was planted. This is the only module that opens data/answers.json."""
from __future__ import annotations

import json
import sqlite3

from .procedures import DATA

TUNED_ON = {f"P{n:02}" for n in range(1, 11)}  # the first ten procedures were used while building; the rest were not


def load_answers() -> dict:
    return json.loads((DATA / "answers.json").read_text(encoding="utf-8"))


def score(db: sqlite3.Connection, answers: dict, procedures: set[str] | None = None) -> dict:
    planted = {rule: kind for rule, kind in answers["findings"].items() if procedures is None or rule[:3] in procedures}
    real = {rule for rule, kind in planted.items() if kind in ("document", "practice")}
    traps = {rule for rule, kind in planted.items() if kind == "exception"}
    found = {row["rule"]: row["probably"] for row in db.execute("SELECT rule, probably FROM findings") if row["rule"] in planted}
    hits = real & found.keys()

    results = {(row["ticket"], row["rule"]): row["result"] for row in db.execute("SELECT ticket, rule, result FROM readings")}
    places = [(ticket, rule, answer["result"]) for ticket, rules in answers["tickets"].items() for rule, answer in rules.items() if rule in planted]
    return {
        "planted": len(real), "found": len(hits), "missed": sorted(real - hits),
        "false_alarms": sorted(found.keys() - real), "traps": len(traps), "traps_sprung": len(traps & found.keys()),
        "right_kind": sum(found[rule] == planted[rule] for rule in hits),
        "wrong_kind": sorted(rule for rule in hits if found[rule] != planted[rule]),
        "answers": len(places), "answers_right": sum(results.get((ticket, rule)) == result for ticket, rule, result in places),
    }


def report(name: str, total: dict, unseen: dict) -> str:
    def line(label: str, value: dict) -> str:
        return (f"  {label:<28} {value['found']:>2} of {value['planted']} found, {len(value['false_alarms'])} false alarms, "
                f"{value['right_kind']} with the right kind, {value['answers_right']} of {value['answers']} answers right")
    parts = [name, line("all 30 procedures", total), line("20 not used while building", unseen)]
    if total["missed"]:
        parts.append(f"  missed: {', '.join(total['missed'])}")
    if total["false_alarms"]:
        parts.append(f"  false alarms: {', '.join(total['false_alarms'])}")
    return "\n".join(parts)
