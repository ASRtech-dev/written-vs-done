+++
id = "P15"
title = "Customer cannot be reached"
owner = "Customer Care"
version = 2
reviewed = 2025-01-14

[[rule]]
id = "P15-R1"
ask = "How many calls were made before the claim was paused?"
type = "count"
must = "at least"
value = 3
unit = "calls"
text = "three calls"

[[rule]]
id = "P15-R2"
ask = "How long without an answer was the ticket kept open before it was closed?"
type = "time"
must = "at least"
value = 14
unit = "days"
text = "14 days"
+++

# Customer cannot be reached

Try at least three calls on different days before you pause a claim.
Close the ticket after 14 days without an answer.
Write the date of every attempt in the ticket.
