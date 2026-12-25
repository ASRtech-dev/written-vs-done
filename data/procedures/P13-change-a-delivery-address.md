+++
id = "P13"
title = "Change a delivery address"
owner = "Customer Care"
version = 2
reviewed = 2025-06-24

[[rule]]
id = "P13-R1"
ask = "How many identity questions were asked before the change?"
type = "count"
must = "at least"
value = 2
unit = "questions"
text = "two identity questions"

[[rule]]
id = "P13-R2"
ask = "How long did it take to change the address?"
type = "time"
must = "at most"
value = 24
unit = "hours"
text = "24 hours"
+++

# Change a delivery address

Ask at least two identity questions before you change an address.
Make the change within 24 hours.
Send a message to the old and the new contact details.
