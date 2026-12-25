+++
id = "P08"
title = "Handle a complaint"
owner = "Quality"
version = 3
reviewed = 2025-07-01

[[rule]]
id = "P08-R1"
ask = "How long did it take to confirm that the complaint was received?"
type = "time"
must = "at most"
value = 2
unit = "working days"
text = "2 working days"

[[rule]]
id = "P08-R2"
ask = "How many contacts did the customer need before the complaint went to a team lead?"
type = "count"
must = "at most"
value = 2
unit = "contacts"
text = "two contacts"
+++

# Handle a complaint

Confirm every complaint within 2 working days.
After two contacts without a solution, hand the complaint to a team lead.
Never ask the customer to tell the whole story again.
