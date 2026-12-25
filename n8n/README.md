# The n8n part

| File | Starts | Does |
|---|---|---|
| `1-weekly-check.json` | Monday at 8:00, or by hand | Asks for new findings and writes to the owner of each procedure |
| `2-decision.json` | The link in the email | Form for the decision, message to the team or to the team lead |
| `3-something-failed.json` | When one of the other two fails | Says which step failed and why |

What makes it safe to leave alone:

- **Nothing gets lost.** A finding is marked as sent only after the email is out.
- **Nobody is asked twice.** Sent and decided findings do not come back while that version of the procedure is in use.
- **Short failures repair themselves.** Calls and emails are tried three times.
- **A person decides.** The service refuses a decision without a name, a second decision for the same version, and anything sent by a web page.

To use them in your own n8n, import the three files, choose your mail account in the email steps and write your addresses in the step called "Settings" of the first two. All three are switched off after the import. `demo/mailbox.json` is only the pretend mailbox of `docker compose up`.
