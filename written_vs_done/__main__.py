"""python -m written_vs_done <command>"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import ai, readings as store, simple
from .measure import report
from .procedures import ROOT, load_procedures, load_tickets
from .site import RUNS, evaluate, write_site


def latest_run() -> str:
    """The newest AI run by the date written inside it; file dates change when a repository is copied."""
    runs = [(store.load(path)[1].get("read_on", ""), path.stem) for path in RUNS.glob("*.jsonl") if path.stem != "simple"]
    return max(runs)[1] if runs else "simple"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="written_vs_done", description="Find procedures that no longer match the work.")
    commands = parser.add_subparsers(dest="command", required=True)
    read = commands.add_parser("read", help="read the tickets (simple search, or a Gemini model with GEMINI_API_KEY)")
    read.add_argument("--reader", help='a Gemini model name, or "simple" for the search without AI; by default the first model that answers')
    read.add_argument("--window", action="store_true", help="ask for the key in a small window")
    for name, text in {"find": "list where written and done differ", "measure": "compare the findings with what was planted", "site": "write the data of the demo page", "serve": "start the local service for n8n"}.items():
        command = commands.add_parser(name, help=text)
        command.add_argument("--run", default=None, help="name of a file in runs/, without .jsonl")
        if name == "serve":
            command.add_argument("--port", type=int, default=8765)
            command.add_argument("--host", default="127.0.0.1")
            command.add_argument("--state", type=Path, default=ROOT / "state.db", help="where decisions are kept")
    args = parser.parse_args(argv)
    procedures, tickets = load_procedures(), load_tickets()

    if args.command == "read":
        if args.reader == "simple":
            result, about = simple.read_all(procedures, tickets), {"reader": "simple search, no AI"}
        else:
            try:
                key = ai.ask_for_key(args.window)
            except RuntimeError as error:
                print(error, file=sys.stderr)
                return 1
            result, about = None, {}
            for model in [args.reader] if args.reader else ai.MODELS:
                print(f"Reading {len(tickets)} tickets with {model}, one request per procedure. It takes a few minutes.", flush=True)
                progress = RUNS / f"{model}.partial.json"
                try:
                    result, about = ai.read_all(procedures, tickets, model, key, progress=progress)
                except ai.ModelUnavailable as error:
                    print(f"  {model} cannot do it now. {error}", flush=True)
                    continue
                except RuntimeError as error:
                    print(error, file=sys.stderr)
                    return 1
                progress.replace(RUNS / f"{model}.raw.json")  # everything the model said, to look into mistakes
                args.reader = model
                break
            if result is None:
                print("No model is free right now. Run it again later: it continues where it stopped.", file=sys.stderr)
                return 1
        path = RUNS / f"{args.reader}.jsonl"
        store.save(path, result, about)
        print(f"{len(result)} answers saved in runs/{path.name}")
        args.run = path.stem

    run = RUNS / f"{args.run or latest_run()}.jsonl"
    if args.command in ("read", "measure"):
        runs = [run] if args.command == "read" or args.run else sorted(RUNS.glob("*.jsonl"))
        for path in runs:
            result = evaluate(path)
            print(report(result["about"]["reader"], result["total"], result["unseen"]))
    elif args.command == "find":
        for finding in evaluate(run)["findings"]:
            print(f"{finding['rule']}  {finding['title']}: written «{finding['says']}», done «{finding['done']}» "
                  f"({finding['differs']} of {finding['relevant']} tickets, {finding['agents']} agent{'s' if finding['agents'] != 1 else ''}; probably the {finding['probably']})")
    elif args.command == "site":
        print(f"Written: {write_site(run)}")
    elif args.command == "serve":
        from .server import serve
        server = serve(run, args.port, args.host, args.state)
        print(f"Serving {run.name} on http://{args.host}:{args.port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
