+++
id = "P22"
title = "Questions from a partner shop"
owner = "Partner Management"
version = 2
reviewed = 2025-05-28

[[rule]]
id = "P22-R1"
ask = "How long did it take to answer the partner?"
type = "time"
must = "at most"
value = 8
unit = "hours"
text = "8 hours"

[[rule]]
id = "P22-R2"
ask = "Where did the answer go out from?"
type = "choice"
must = "exactly"
value = "mailbox"
text = "the shared mailbox"
options = { mailbox = "the shared partner mailbox", personal = "an agent's own email address" }
+++

# Questions from a partner shop

Answer every partner within 8 hours.
Use the shared mailbox so that colleagues can follow the case.
Add the shop number to the subject.
