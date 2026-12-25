+++
id = "P03"
title = "Book the courier"
owner = "Logistics"
version = 2
reviewed = 2025-01-20

[[rule]]
id = "P03-R1"
ask = "How long did it take from the booking to the collection of the device?"
type = "time"
must = "at most"
value = 2
unit = "working days"
text = "2 working days"

[[rule]]
id = "P03-R2"
ask = "Which courier collected the device?"
type = "choice"
must = "exactly"
value = "nordpost"
text = "Nordpost"
options = { nordpost = "Nordpost", relay = "Relay" }
instead = { relay = "Relay" }
+++

# Book the courier

Book the collection with Nordpost.
The device has to be collected within 2 working days.
Exception: on islands and in regions with a public holiday it may take longer; write the reason in the ticket.
