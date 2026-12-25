"""Loads the written side: one Markdown file per procedure, with its checkable rules on top."""
from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


@dataclass(frozen=True)
class Rule:
    id: str
    ask: str            # the question a ticket has to answer
    type: str           # money, percent, count, time or choice
    must: str           # exactly, at most, at least
    value: float | str  # what the procedure says
    text: str           # the words in the procedure that state it
    unit: str = ""
    options: dict[str, str] = field(default_factory=dict)
    short: dict[str, str] = field(default_factory=dict)    # how to show an option in a few words
    instead: dict[str, str] = field(default_factory=dict)  # wording for the correction, where one makes sense


@dataclass(frozen=True)
class Procedure:
    id: str
    title: str
    owner: str
    version: int
    reviewed: str
    body: str
    rules: tuple[Rule, ...]


def load_procedures(folder: Path = DATA / "procedures") -> list[Procedure]:
    procedures = []
    for path in sorted(folder.glob("*.md")):
        _, header, body = path.read_text(encoding="utf-8").split("+++", 2)
        meta = tomllib.loads(header)
        rules = tuple(Rule(**rule) for rule in meta.pop("rule"))
        for rule in rules:
            if rule.text not in body:
                raise ValueError(f"{path.name}: the text of {rule.id} is not in the procedure")
        procedures.append(Procedure(**{**meta, "reviewed": str(meta["reviewed"])}, body=body.strip(), rules=rules))
    return procedures


def load_tickets(path: Path = DATA / "tickets.jsonl") -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
