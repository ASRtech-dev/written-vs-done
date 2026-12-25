"""A small local service for n8n: ask for new findings, send a decision back. Listens on this computer only."""
from __future__ import annotations

import json
import re
import sqlite3
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import readings as store
from .compare import build_database, findings
from .procedures import ROOT, load_procedures, load_tickets

DECISIONS = {"change_document", "help_team", "exception"}
MAX_BODY = 20_000


class Desk:
    """Keeps which findings were already sent and what was decided, so that nobody is asked twice."""

    def __init__(self, run: Path, state: Path):
        self.run = run
        self.approved = state.parent / "approved"
        self.lock = threading.Lock()  # n8n sends many calls at once
        self.cache: tuple[float, list[dict]] | None = None
        self.db = sqlite3.connect(state, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS sent (rule TEXT, version INTEGER, sent_at TEXT, PRIMARY KEY (rule, version));
            CREATE TABLE IF NOT EXISTS decisions (rule TEXT, version INTEGER, decision TEXT, decided_by TEXT, note TEXT,
                                                  new_body TEXT, decided_at TEXT, PRIMARY KEY (rule, version));
            CREATE TABLE IF NOT EXISTS approved (procedure TEXT, version INTEGER, body TEXT, approved_by TEXT, approved_at TEXT,
                                                 PRIMARY KEY (procedure, version));
        """)

    def all(self) -> list[dict]:
        changed = self.run.stat().st_mtime
        if self.cache is None or self.cache[0] != changed:
            procedures = load_procedures()
            readings, _ = store.load(self.run)
            db = build_database(procedures, load_tickets(), readings)
            try:
                self.cache = (changed, findings(db, procedures))
            finally:
                db.close()
        return self.cache[1]

    def close(self) -> None:
        self.db.close()

    def new(self) -> list[dict]:
        known = {(row["rule"], row["version"]) for row in self.db.execute("SELECT rule, version FROM sent UNION SELECT rule, version FROM decisions")}
        keep = ("rule", "procedure", "title", "owner", "version", "says", "suggested", "done", "differs", "relevant", "agents", "probably", "first_seen", "new_body")
        return [
            {**{k: f[k] for k in keep}, "example": next(c["note"] for c in f["cases"] if c["result"] == "differs")}
            for f in self.all() if (f["rule"], f["version"]) not in known
        ]

    def find(self, rule: str) -> dict:
        finding = next((f for f in self.all() if f["rule"] == rule), None)
        if finding is None:
            raise LookupError(f"No finding for {rule}")
        return finding

    def sent(self, rule: str) -> dict:
        """Called after the message is out. If sending fails, the finding stays new and goes out next time."""
        self.db.execute("INSERT OR IGNORE INTO sent VALUES (?,?,?)", (rule, self.find(rule)["version"], now()))
        return {"rule": rule, "sent": True}

    def decide(self, rule: str, body: dict) -> dict:
        finding = self.find(rule)
        decision, person = body.get("decision"), str(body.get("decided_by") or "").strip()
        if decision not in DECISIONS:
            raise ValueError(f"decision must be one of {', '.join(sorted(DECISIONS))}")
        if not person:
            raise ValueError("decided_by is empty: a person has to decide")
        if self.db.execute("SELECT 1 FROM decisions WHERE rule = ? AND version = ?", (rule, finding["version"])).fetchone():
            raise FileExistsError(f"{rule} was already decided for version {finding['version']}")
        result = {"rule": rule, "title": finding["title"], "owner": finding["owner"], "decision": decision, "decided_by": person,
                  "says": finding["says"], "done": finding["done"], "new_version": None, "new_body": None}
        if decision == "change_document":
            result |= self.approve(finding, str(body.get("new_body") or "").strip(), person)
        self.db.execute("INSERT INTO decisions VALUES (?,?,?,?,?,?,?)",
                        (rule, finding["version"], decision, person, str(body.get("note") or ""), result["new_body"], now()))
        return result

    def approve(self, finding: dict, own_text: str, person: str) -> dict:
        """Saves the approved text as a new version. A second change to the same procedure builds on the first."""
        last = self.db.execute("SELECT version, body FROM approved WHERE procedure = ? ORDER BY version DESC LIMIT 1", (finding["procedure"],)).fetchone()
        version, text = (last["version"], last["body"]) if last else (finding["version"], finding["body"])
        if own_text:
            text = own_text
        elif finding["suggested"] and finding["says"] in text:
            text = text.replace(finding["says"], finding["suggested"], 1)
        else:
            raise ValueError("There is no suggested text for this one: please write the new text")
        version += 1
        self.approved.mkdir(parents=True, exist_ok=True)
        note = f"Version {version}, approved by {person} on {now()[:10]}. Changes {finding['rule']}."
        (self.approved / f"{finding['procedure']}-v{version}.md").write_text(f"{text}\n\n---\n{note}\n", encoding="utf-8", newline="\n")
        self.db.execute("INSERT INTO approved VALUES (?,?,?,?,?)", (finding["procedure"], version, text, person, now()))
        return {"new_version": version, "new_body": text}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def make_handler(desk: Desk) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        timeout = 15  # seconds without data before a stuck connection is dropped

        def answer(self, status: int, body: object) -> None:
            data = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except ConnectionError:  # the other side hung up; there is nobody to answer
                pass

        def do_GET(self) -> None:
            if self.path == "/health":
                return self.answer(200, {"ok": True})
            if self.path == "/findings":
                with desk.lock:
                    found = desk.new()
                return self.answer(200, found)
            self.answer(404, {"error": "Not found"})

        def do_POST(self) -> None:
            # Browsers always say which page a POST comes from. n8n does not, so a web page can never decide for a person.
            if self.headers.get("Origin") or self.headers.get("Sec-Fetch-Site"):
                return self.answer(403, {"error": "Not from a web page"})
            size = self.headers.get("Content-Length") or "0"
            if not size.isdigit():
                return self.answer(400, {"error": "Bad Content-Length"})
            length = int(size)
            if length > MAX_BODY:
                return self.answer(413, {"error": "Too large"})
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
                match = re.fullmatch(r"/findings/(P\d\d-R\d)/(sent|decision)", self.path)
                if match and isinstance(body, dict):
                    rule, action = match.groups()
                    with desk.lock:
                        result = desk.sent(rule) if action == "sent" else desk.decide(rule, body)
                    return self.answer(200, result)
                self.answer(404, {"error": "Not found"})
            except (ValueError, UnicodeDecodeError) as error:
                self.answer(400, {"error": str(error)})
            except LookupError as error:
                self.answer(404, {"error": str(error)})
            except FileExistsError as error:
                self.answer(409, {"error": str(error)})

        def log_message(self, *_: object) -> None:
            pass

    return Handler


class Server(ThreadingHTTPServer):
    request_queue_size = 64  # the default of 5 drops calls when all findings are marked at once
    desk: Desk


def serve(run: Path, port: int = 8765, host: str = "127.0.0.1", state: Path = ROOT / "state.db") -> Server:
    desk = Desk(run, state)
    server = Server((host, port), make_handler(desk))
    server.desk = desk
    return server
