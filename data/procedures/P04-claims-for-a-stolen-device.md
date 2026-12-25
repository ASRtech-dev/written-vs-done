+++
id = "P04"
title = "Claims for a stolen device"
owner = "Claims Operations"
version = 4
reviewed = 2025-05-15

[[rule]]
id = "P04-R1"
ask = "What proof of the theft was accepted?"
type = "choice"
must = "exactly"
value = "report"
text = "police report number"
options = { report = "a police report number", none = "no police report: only the customer's word or a promise to send it later" }
short = { none = "no police report" }

[[rule]]
id = "P04-R2"
ask = "How long after the theft did the customer report it to us?"
type = "time"
must = "at most"
value = 48
unit = "hours"
text = "48 hours"
+++

# Claims for a stolen device

Accept a theft claim only with a police report number.
The customer has to tell us within 48 hours of the theft.
Block the device number on the same day.
