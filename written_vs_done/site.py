"""Writes the data of the public demo page (docs/). Nothing here talks to a model."""
from __future__ import annotations

import json
from contextlib import closing
from pathlib import Path

from . import readings as store
from .compare import build_database, findings
from .measure import TUNED_ON, load_answers, score
from .procedures import ROOT, load_procedures, load_tickets

RUNS = ROOT / "runs"


def evaluate(path: Path) -> dict:
    procedures, tickets, answers = load_procedures(), load_tickets(), load_answers()
    readings, about = store.load(path)
    unseen = {p.id for p in procedures} - TUNED_ON
    with closing(build_database(procedures, tickets, readings)) as db:
        return {"about": about, "procedures": procedures, "findings": findings(db, procedures),
                "total": score(db, answers), "unseen": score(db, answers, unseen)}


def results_table(rows: list[tuple[str, dict]]) -> str:
    lines = ["| | Found | False alarms | Traps it fell for |", "|---|---|---|---|"]
    lines += [f"| {name} | {s['found']} of {s['planted']} | {len(s['false_alarms'])} | {s['traps_sprung']} of {s['traps']} |" for name, s in rows]
    return "\n".join(lines)


def write_readme(rows: list[tuple[str, dict]], path: Path = ROOT / "README.md") -> None:
    """The numbers in the README come from the measurement, never from hand."""
    before, rest = path.read_text(encoding="utf-8").split("<!-- results -->")
    _, after = rest.split("<!-- /results -->")
    path.write_text(f"{before}<!-- results -->\n{results_table(rows)}\n<!-- /results -->{after}", encoding="utf-8", newline="\n")


def write_site(main: Path, baseline: Path = RUNS / "simple.jsonl", target: Path = ROOT / "docs" / "data" / "demo.json") -> Path:
    best, simple = evaluate(main), evaluate(baseline)
    answers = load_answers()["findings"]
    names = {rule.id: {"title": p.title, "ask": rule.ask} for p in best["procedures"] for rule in p.rules}
    listed = [{**finding, "planted": answers[finding["rule"]]} for finding in best["findings"]]
    data = {
        "reader": best["about"], "rules": names, "findings": listed,
        "measured": {"main": {k: best[k] for k in ("total", "unseen")}, "simple": {"name": simple["about"]["reader"], **{k: simple[k] for k in ("total", "unseen")}}},
        "size": {"procedures": len(best["procedures"]), "tickets": len(load_tickets()), "rules": len(names)},
    }
    if target.is_relative_to(ROOT):
        rows = [("Without AI (keywords and numbers)", simple["total"])]
        if main != baseline:
            rows.insert(0, (f"With AI ({best['about']['reader']})", best["total"]))
        write_readme(rows)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return target
