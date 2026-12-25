# Written vs. Done

**Finds procedures that no longer match what the team really does, and asks a person who is right.**

[![check](https://github.com/ASRtech-dev/written-vs-done/actions/workflows/check.yml/badge.svg)](https://github.com/ASRtech-dev/written-vs-done/actions/workflows/check.yml)
![Python 3.11+, nothing to install](https://img.shields.io/badge/python-3.11%2B%2C_nothing_to_install-3776ab?logo=python&logoColor=white)
![n8n](https://img.shields.io/badge/automation-n8n-ea4b71?logo=n8n&logoColor=white)
[![MIT](https://img.shields.io/badge/licence-MIT-00a86b)](LICENSE)

### [▶ Try the demo](https://asrtech-dev.github.io/written-vs-done/) (two minutes, nothing to install)

![The document says €50, the team charges €35. A person decides that the document is old, and version 4 is ready.](docs/media/demo.gif)

A procedure is written once. Then the work changes. People adapt, but an AI agent repeats what the document says. This tool reads closed tickets, compares them with the procedure and puts both sentences side by side. Then somebody has to decide: is the document old, or does the team need help?

The company, the tickets and the mistakes are fictional.

## Results

Before the first run, 25 mismatches were hidden in the 200 tickets, plus 10 traps: cases that look wrong but are allowed exceptions.

![With AI: 24 of 25 found and no false alarms. Without AI: 21 of 25 found and 8 false alarms.](docs/media/results.png)

<!-- results -->
| | Found | False alarms | Traps it fell for |
|---|---|---|---|
| With AI (gemini-3.5-flash-lite) | 24 of 25 | 0 | 0 of 10 |
| Without AI (keywords and numbers) | 21 of 25 | 8 | 6 of 10 |
<!-- /results -->

The AI read 389 of 400 facts correctly. On the 20 procedures that were not used while building, it found 15 of 16. The one it missed is listed in the demo.

The search without AI is there on purpose: if the model does not beat it, it is not worth its cost.

## The whole flow

Every Monday, n8n writes to the owner of each procedure. The owner decides on a form. The team gets the new version.

![n8n runs the weekly check, the owner reads the email and decides on a form, and the team gets version 4.](docs/media/n8n.gif)

```mermaid
flowchart LR
    T[Closed tickets] --> A["AI reads<br>what was done"]
    P[Procedures] --> C
    A --> C["Python compares<br>dates, amounts, limits"]
    C --> S["SQL finds<br>the pattern"]
    S --> E["n8n writes<br>to the owner"]
    E --> D{"A person<br>decides"}
    D -->|the document is old| V[New version, team informed]
    D -->|the team needs help| L[Team lead helps in private]
    D -->|allowed exception| N[Nothing changes]
```

The AI never says who is right. It reports what a note says and copies the words that prove it. A quote that is not in the ticket is refused.

<details>
<summary><b>The two n8n workflows</b></summary>

![The weekly check: seven steps, all green, 24 emails sent](docs/media/n8n-weekly.png)
![The decision form: three answers, one path for errors](docs/media/n8n-decision.png)

A third workflow reports when one of these fails. [What makes them safe to leave alone](n8n/README.md).
</details>

## What went wrong first

The first AI run found only 19 of 25, fewer than the search without AI. Whole procedures came back empty.

The model was not the problem. My check throws away every answer without a quote, but the format I asked for said that the quote was optional. The model often left it out, and 102 good answers were lost. Running the old version again on two procedures showed it: in one of them, 13 questions were answered but only 6 had a quote.

Three things changed: the quote is now required, a refused answer gets one second chance, and an exception counts only for the rule it belongs to. A test now fails if the check and the format ever disagree again. The first run is kept in [`runs/first-try`](runs/first-try).

## Where to look

| If you want to see | Open |
|---|---|
| How I keep an AI model honest | [`ai.py`](written_vs_done/ai.py): real quotes only, one second chance, no judgement |
| How I measure it | [`measure.py`](written_vs_done/measure.py) and the saved answers in [`runs/`](runs) |
| SQL | [`findings.sql`](sql/findings.sql): old document or one person's habit? |
| An automation that can run alone | [`n8n/`](n8n): retries, an error workflow, no message lost or sent twice |
| How I explain a process to people | [The one-page guide for procedure owners](guide/HOW_TO_DECIDE.md) |
| Tests | [`test_all.py`](tests/test_all.py): 30, run on every change |

## Run it

Python 3.11 or newer. There is nothing else to install.

```bash
python -m written_vs_done find       # where written and done differ
python -m written_vs_done measure    # repeats the numbers above, no key needed
python -m http.server 8088 -d docs   # the demo, on http://localhost:8088 (Windows: Open_demo.bat)
python -m unittest                   # the tests
```

**With n8n and a pretend mailbox:** run `docker compose up`, open http://localhost:5680, choose the workflow "weekly check" and press *Execute*. The emails arrive at http://localhost:8026.

**With a Gemini model:** set `GEMINI_API_KEY` and run `python -m written_vs_done read`. On Windows, `Read_with_Gemini.bat` asks for the key and does not save it. It takes about 30 requests, uses the first model that answers, and continues where it stopped if it is cut off.

## What it does not prove

- The tickets are invented, and the same AI assistant (Claude) helped to write them and the code. Real tickets are messier.
- The first ten procedures were used while building, and the other twenty are measured separately. After the first run I looked at the mistakes in all thirty, so the twenty are no longer completely new to me.
- Each procedure lists its checkable rules at the top. Writing that list is manual work, and rules such as "be friendly" cannot be checked this way.
- An approved text is saved as a new version, but it does not replace the procedure by itself. Somebody copies it to `data/procedures` and changes the rule at the top.
- The limits for "the document is probably old" (60% of the tickets and three agents) are a choice, not a result. The planted answers use the same limits, so the measurement tests the reading, not the limits.

## Before using it with real tickets

Put the decision form behind a login: in this demo, anybody who can open it can decide. Remove personal data first, ask the works council and the data protection officer, and show agent names only to the team lead. This tool is meant to fix documents, not to watch people.

## Who made it

**Alejandro Sánchez Ramírez**, process analyst in Berlin. For four years I worked with procedures, quality checks and escalations for 14 European markets. Now I also build the automation. I made this project with Claude Code.

I am looking for a role in process automation, AI operations or knowledge management in Berlin, and I am available now.
[LinkedIn](https://www.linkedin.com/in/sralejandrodeutschland/) · [Portfolio](https://www.atramsystems.com) · [Nexus Command](https://github.com/ASRtech-dev/nexus-command), my process analysis workspace
