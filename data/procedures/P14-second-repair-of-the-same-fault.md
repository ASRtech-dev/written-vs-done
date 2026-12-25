+++
id = "P14"
title = "Second repair of the same fault"
owner = "Claims Operations"
version = 3
reviewed = 2025-05-06

[[rule]]
id = "P14-R1"
ask = "How long after the first repair was the second one accepted as a repeat repair?"
type = "time"
must = "at most"
value = 90
unit = "days"
text = "90 days"

[[rule]]
id = "P14-R2"
ask = "How much excess did the customer pay for the repeat repair?"
type = "money"
must = "exactly"
value = 0
unit = "EUR"
text = "no excess"
+++

# Second repair of the same fault

If the same fault comes back within 90 days of the repair, repair it again.
Exception: if the first repair waited for a spare part, the limit is 120 days.
The customer pays no excess for a repeat repair.
