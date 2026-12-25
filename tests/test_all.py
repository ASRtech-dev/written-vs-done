import contextlib
import http.client
import io
import json
import tempfile
import threading
import socket
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from unittest import mock

from written_vs_done import ai, simple
from written_vs_done.compare import build_database, findings, say, suggest
from written_vs_done.measure import load_answers, score
from written_vs_done.procedures import ROOT, load_procedures, load_tickets
from written_vs_done.readings import follows, quote_is_real, to_value, working_days
from written_vs_done.server import serve
from written_vs_done.site import RUNS, evaluate

PROCEDURES, TICKETS, ANSWERS = load_procedures(), load_tickets(), load_answers()
RULES = {rule.id: rule for p in PROCEDURES for rule in p.rules}


def perfect_readings() -> list[dict]:
    """What a reader without mistakes would return, built from the planted answers."""
    notes, result = {t["id"]: t["note"] for t in TICKETS}, []
    for ticket, rules in ANSWERS["tickets"].items():
        for rule, answer in rules.items():
            value = {"choice": answer["value"]} if RULES[rule].type == "choice" else {"amount": answer["value"], "unit": RULES[rule].unit}
            result.append({"ticket": ticket, "rule": rule, **value, "exception": answer["result"] == "exception", "quote": notes[ticket]})
    return result


class Data(unittest.TestCase):
    def test_the_set_is_what_the_readme_says(self):
        kinds = list(ANSWERS["findings"].values())
        self.assertEqual((len(PROCEDURES), len(TICKETS), len(RULES)), (30, 200, 60))
        self.assertEqual((kinds.count("document"), kinds.count("practice"), kinds.count("exception")), (14, 11, 10))

    def test_every_ticket_belongs_to_a_procedure(self):
        self.assertEqual({t["procedure"] for t in TICKETS}, {p.id for p in PROCEDURES})


class Values(unittest.TestCase):
    def value(self, rule, **reading):
        return to_value(RULES[rule], reading)

    def test_weekends_do_not_count_as_working_days(self):
        self.assertEqual(working_days(date(2026, 9, 3), date(2026, 9, 16)), 9)
        self.assertEqual(self.value("P05-R2", start="2026-09-03", end="2026-09-16"), 9)

    def test_units_are_converted_to_the_unit_of_the_rule(self):
        self.assertEqual(self.value("P01-R2", amount=3, unit="days"), 72)
        self.assertEqual(self.value("P01-R2", start="2026-11-03T22:10", end="2026-11-04T08:10"), 10)
        self.assertEqual(self.value("P07-R1", amount=2, unit="weeks"), 14)
        self.assertEqual(self.value("P03-R1", amount=14, unit="days"), 10)

    def test_an_unknown_answer_is_no_answer(self):
        self.assertIsNone(self.value("P03-R2", choice="pigeon"))
        self.assertIsNone(self.value("P05-R2", start="2026-09-16", end="2026-09-03"))
        self.assertIsNone(self.value("P05-R2", start="soon", end="later"))
        self.assertIsNone(self.value("P02-R1"))

    def test_unexpected_answers_do_not_stop_a_run(self):
        self.assertEqual(self.value("P05-R2", amount=8, unit="business days"), 8)
        self.assertEqual(self.value("P01-R2", start="2026-09-11T09:00+02:00", end="2026-09-14T09:00"), 72)
        self.assertIsNone(self.value("P02-R1", amount="35 EUR"))

    def test_limits(self):
        self.assertTrue(follows(RULES["P05-R2"], 5))
        self.assertFalse(follows(RULES["P05-R2"], 6))
        self.assertFalse(follows(RULES["P10-R1"], 2))
        self.assertFalse(follows(RULES["P02-R1"], 35))

    def test_a_quote_has_to_be_in_the_note(self):
        self.assertTrue(quote_is_real({"quote": "paid the 35 EUR"}, "Customer paid the 35 EUR online."))
        self.assertFalse(quote_is_real({"quote": "paid 50 EUR"}, "Customer paid the 35 EUR online."))
        self.assertFalse(quote_is_real({"quote": ""}, "Anything"))


class Patterns(unittest.TestCase):
    def setUp(self):
        self.db = build_database(PROCEDURES, TICKETS, perfect_readings())
        self.addCleanup(self.db.close)

    def test_a_perfect_reader_finds_everything_and_nothing_else(self):
        result = score(self.db, ANSWERS)
        self.assertEqual((result["found"], result["false_alarms"], result["traps_sprung"], result["wrong_kind"]), (25, [], 0, []))
        self.assertEqual(result["answers_right"], result["answers"])

    def test_the_correction_is_written_in_the_words_of_the_procedure(self):
        texts = {f["rule"]: f["suggested"] for f in findings(self.db, PROCEDURES) if f["probably"] == "document"}
        self.assertEqual(texts["P02-R1"], "€35")
        self.assertEqual(texts["P03-R2"], "Relay")
        self.assertEqual(texts["P05-R2"], "9 working days")
        self.assertEqual(texts["P26-R1"], "one photo")
        self.assertEqual(texts["P20-R2"], "€120 voucher")

    def test_a_correction_is_never_invented(self):
        listed = {f["rule"]: f for f in findings(self.db, PROCEDURES)}
        self.assertEqual((listed["P18-R1"]["done"], listed["P18-R1"]["suggested"], listed["P18-R1"]["new_body"]), ("only by voice", None, None))
        for finding in listed.values():
            if finding["probably"] == "document":
                self.assertTrue(finding["suggested"], finding["rule"])
                self.assertNotEqual(finding["new_body"], finding["body"])

    def test_words_for_counts(self):
        self.assertEqual(say(RULES["P13-R1"], 1), "one identity question")
        self.assertEqual(suggest(RULES["P15-R1"], [2, 2, 3]), 2)


class Reader(unittest.TestCase):
    def test_the_prompt_never_reveals_what_is_expected(self):
        procedure = PROCEDURES[1]
        prompt = ai.build_prompt(procedure, [t for t in TICKETS if t["procedure"] == procedure.id])
        for word in ("differs", "outdated", "contradict", "planted"):
            self.assertNotIn(word, prompt.lower())

    def test_invented_quotes_and_strange_answers_are_dropped(self):
        ticket = TICKETS[0]
        procedure = next(p for p in PROCEDURES if p.id == ticket["procedure"])
        good = {"ticket": ticket["id"], "rule": procedure.rules[0].id, "answered": True, "exception": False, "choice": "nordpost", "amount": 1, "quote": ticket["note"][:20]}
        answers = [good, good, {**good, "rule": "P99-R1"}, {**good, "rule": procedure.rules[1].id, "quote": "never written"},
                   {**good, "rule": procedure.rules[1].id, "quote": None}, {**good, "rule": procedure.rules[1].id, "choice": None, "amount": None},
                   {**good, "answered": False}]
        kept, refused = ai.keep_valid(answers, procedure, [ticket])
        self.assertEqual(len(kept), 1)
        self.assertEqual([r["reason"] for r in refused], ["answered twice", "unknown ticket or rule", "quote not in the note", "no quote", "no value"])

    def test_what_is_checked_is_also_required_from_the_model(self):
        self.assertLessEqual({"ticket", "rule", "answered", "quote", "exception"}, set(ai.SCHEMA["items"]["required"]))

    def test_refused_answers_get_one_second_chance(self):
        procedure, by_place, prompts = PROCEDURES[0], {(r["ticket"], r["rule"]): r for r in perfect_readings()}, []
        mine = [t for t in TICKETS if t["procedure"] == procedure.id]

        def forgets_quotes(prompt, model, key):
            prompts.append(prompt)
            answers = [{**by_place[t["id"], rule.id], "answered": True} for t in mine for rule in procedure.rules]
            return (answers if len(prompts) == 2 else [{**a, "quote": ""} if a["rule"].endswith("R2") else a for a in answers]), {}

        result = ai.read_procedure(procedure, mine, "model", "key", forgets_quotes)
        self.assertEqual((len(prompts), len(result["readings"]), result["asked_again"], result["refused"]), (2, 14, 7, []))
        self.assertNotIn("rule P01-R1", prompts[1].split(ai.AGAIN)[1])

    def test_a_whole_run_with_a_stand_in_for_the_model(self):
        by_place = {(r["ticket"], r["rule"]): r for r in perfect_readings()}

        def stand_in(prompt, model, key):
            tickets = [t["ticket"] for t in json.loads(prompt.split("TICKETS\n")[1])]
            rules = [q["rule"] for q in json.loads(prompt.split("QUESTIONS\n")[1].split("\n\nTICKETS")[0])]
            return [{**by_place[t, r], "answered": True} for t in tickets for r in rules], {"promptTokenCount": 10, "candidatesTokenCount": 5}

        with contextlib.redirect_stdout(io.StringIO()):
            readings, about = ai.read_all(PROCEDURES, TICKETS, key="test", pause=0, call=stand_in)
        self.assertEqual((len(readings), about["tokens_in"], about["asked_again"], about["refused"]), (400, 300, 0, 0))
        with contextlib.closing(build_database(PROCEDURES, TICKETS, readings)) as db:
            self.assertEqual(score(db, ANSWERS)["found"], 25)


    def test_the_reason_and_the_waiting_time_come_from_the_answer(self):
        body = json.dumps({"error": {"message": "Too many requests.\nMore text", "details": [{"retryDelay": "34s"}]}})
        self.assertEqual(ai.explain(429, body), ("429: Too many requests.", 34.0))
        self.assertEqual(ai.explain(502, "<html>"), ("502: <html>", None))

    def test_a_run_that_was_cut_off_continues(self):
        asked = []

        def cut_off(prompt, model, key):
            asked.append(prompt)
            if len(asked) == 3:
                raise RuntimeError("limit reached")
            return [], {}

        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            progress = Path(folder) / "partial.json"
            with self.assertRaises(RuntimeError):
                ai.read_all(PROCEDURES[:5], TICKETS, key="secret-key", pause=0, call=cut_off, progress=progress)
            self.assertNotIn("secret-key", progress.read_text(encoding="utf-8"))
            ai.read_all(PROCEDURES[:5], TICKETS, key="secret-key", pause=0, call=cut_off, progress=progress)
            self.assertEqual(len(asked), 6, "two done, one cut off, three more")
            other = [{**t, "note": t["note"] + " More."} for t in TICKETS]
            ai.read_all(PROCEDURES[:5], other, key="secret-key", pause=0, call=cut_off, progress=progress)
        self.assertEqual(len(asked), 11, "other tickets: nothing old is reused")

    def test_a_dropped_connection_is_tried_again(self):
        with mock.patch("urllib.request.urlopen", side_effect=http.client.RemoteDisconnected("gone")) as opened, \
                mock.patch("time.sleep"), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ai.ModelUnavailable):
                ai.call_gemini("prompt", "model", "key")
        self.assertEqual(opened.call_count, 4)


class Published(unittest.TestCase):
    def test_the_search_without_ai_can_be_repeated(self):
        saved = evaluate(RUNS / "simple.jsonl")["total"]
        with contextlib.closing(build_database(PROCEDURES, TICKETS, simple.read_all(PROCEDURES, TICKETS))) as db:
            again = score(db, ANSWERS)
        self.assertEqual(saved, again)

    def test_every_saved_quote_is_in_its_ticket(self):
        notes = {t["id"]: t["note"] for t in TICKETS}
        for path in RUNS.glob("*.jsonl"):
            for line in path.read_text(encoding="utf-8").splitlines()[1:]:
                reading = json.loads(line)
                self.assertTrue(quote_is_real(reading, notes[reading["ticket"]]), (path.name, reading))


class Service(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.server = serve(RUNS / "simple.jsonl", 0, state=Path(self.folder.name) / "state.db")
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server.desk.close()
        self.folder.cleanup()

    def ask(self, path, body=None, headers=None):
        url = f"http://127.0.0.1:{self.server.server_address[1]}{path}"
        data = None if body is None else json.dumps(body).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {})) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.load(error)

    def test_a_finding_is_sent_once_and_decided_once_by_a_person(self):
        status, first = self.ask("/findings")
        self.assertEqual(status, 200)
        self.assertEqual(self.ask("/findings")[1], first, "still new until the message is out")
        self.assertEqual(self.ask(f"/findings/{first[0]['rule']}/sent", {})[0], 200)
        self.assertEqual(self.ask("/findings")[1], first[1:])
        place = f"/findings/{first[0]['rule']}/decision"
        self.assertEqual(self.ask(place, {"decision": "change_document"})[0], 400)
        self.assertEqual(self.ask(place, {"decision": "delete", "decided_by": "Ana"})[0], 400)
        status, decided = self.ask(place, {"decision": "change_document", "decided_by": "Ana"})
        self.assertEqual((status, decided["new_version"]), (200, first[0]["version"] + 1))
        self.assertEqual(self.ask(place, {"decision": "exception", "decided_by": "Ben"})[0], 409)

    def test_the_approved_text_is_saved_and_changes_add_up(self):
        first = self.ask("/findings/P03-R2/decision", {"decision": "change_document", "decided_by": "Ana"})[1]
        second = self.ask("/findings/P03-R1/decision", {"decision": "change_document", "decided_by": "Ben"})[1]
        self.assertEqual((first["new_version"], second["new_version"]), (3, 4))
        text = (Path(self.folder.name) / "approved" / "P03-v4.md").read_text(encoding="utf-8")
        self.assertIn("Relay", text)
        self.assertNotIn("2 working days", text)
        self.assertIn("approved by Ben", text)

    def test_without_a_suggestion_the_owner_has_to_write(self):
        place = "/findings/P29-R1/decision"
        self.assertEqual(self.ask(place, {"decision": "change_document", "decided_by": "Ana"})[0], 400)
        self.assertEqual(self.ask(place, {"decision": "change_document", "decided_by": "Ana", "new_body": "Show the order."})[1]["new_body"], "Show the order.")

    def test_a_web_page_cannot_decide(self):
        for header in ({"Origin": "https://somewhere.example"}, {"Sec-Fetch-Site": "cross-site"}):
            self.assertEqual(self.ask("/findings/P02-R1/decision", {"decision": "exception", "decided_by": "Nobody"}, header)[0], 403)

    def test_a_wrong_length_is_refused_at_once(self):
        for size in (b"-1", b"abc"):
            with socket.create_connection(("127.0.0.1", self.server.server_address[1]), 3) as connection:
                connection.sendall(b"POST /findings/P02-R1/sent HTTP/1.0\r\nContent-Length: " + size + b"\r\n\r\n")
                self.assertIn(b" 400 ", connection.recv(100))

    def test_many_calls_at_once(self):
        rules = [f["rule"] for f in self.ask("/findings")[1]]
        with ThreadPoolExecutor(40) as pool:
            results = list(pool.map(lambda rule: self.ask(f"/findings/{rule}/sent", {})[0], rules * 3))
        self.assertEqual(set(results), {200})
        self.assertEqual(self.ask("/findings"), (200, []))

    def test_unknown_places(self):
        self.assertEqual(self.ask("/health"), (200, {"ok": True}))
        self.assertEqual(self.ask("/findings/P99-R1/decision", {"decision": "exception", "decided_by": "Ana"})[0], 404)
        self.assertEqual(self.ask("/anything")[0], 404)


class Flows(unittest.TestCase):
    def test_the_workflows_ship_switched_off_with_an_error_flow_and_no_secrets(self):
        flows = {path.name: json.loads(path.read_text(encoding="utf-8")) for path in (ROOT / "n8n").glob("*.json")}
        self.assertEqual(len(flows), 3)
        failed = flows["3-something-failed.json"]["id"]
        for name, flow in flows.items():
            self.assertFalse(flow["active"], name)
            if flow["id"] != failed:
                self.assertEqual(flow["settings"]["errorWorkflow"], failed)
            self.assertNotIn("$env", json.dumps(flow), "n8n blocks it by default")
            self.assertNotRegex(json.dumps(flow), r"(?i)api[_-]?key|password|bearer ")


if __name__ == "__main__":
    unittest.main()
