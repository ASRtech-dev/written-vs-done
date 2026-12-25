+++
id = "P30"
title = "Close a ticket"
owner = "Quality"
version = 4
reviewed = 2025-06-30

[[rule]]
id = "P30-R1"
ask = "How long after closing the ticket was the survey sent?"
type = "time"
must = "at most"
value = 1
unit = "days"
text = "1 day"

[[rule]]
id = "P30-R2"
ask = "How long after closing was the ticket reopened?"
type = "time"
must = "at most"
value = 30
unit = "days"
text = "30 days"
+++

# Close a ticket

Send the survey within 1 day of closing a ticket.
A customer can reopen it for 30 days; after that, open a new one.
Exception: a ticket with a spare part on order can be reopened at any time.
