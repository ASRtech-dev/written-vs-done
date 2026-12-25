+++
id = "P19"
title = "Tablet claims"
owner = "Claims Operations"
version = 2
reviewed = 2025-06-03

[[rule]]
id = "P19-R1"
ask = "How much excess did the customer pay for the tablet?"
type = "money"
must = "exactly"
value = 75
unit = "EUR"
text = "€75"

[[rule]]
id = "P19-R2"
ask = "How long did it take to send the shipping label?"
type = "time"
must = "at most"
value = 24
unit = "hours"
text = "24 hours"
+++

# Tablet claims

The excess for a tablet is €75.
Send the shipping label within 24 hours.
Exception: a claim that arrives at the weekend gets its label on Monday.
