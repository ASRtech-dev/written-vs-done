+++
id = "P11"
title = "Delay at the repair centre"
owner = "Partner Management"
version = 3
reviewed = 2025-02-05

[[rule]]
id = "P11-R1"
ask = "How long after the device arrived at the repair centre was the customer told about the delay?"
type = "time"
must = "at most"
value = 7
unit = "days"
text = "7 days"

[[rule]]
id = "P11-R2"
ask = "Was a loan phone offered?"
type = "choice"
must = "exactly"
value = "yes"
text = "Offer a loan phone"
options = { yes = "a loan phone was offered", no = "no loan phone was offered or available" }
short = { no = "no loan phone" }
instead = { no = "Do not promise a loan phone" }
+++

# Delay at the repair centre

If a repair takes longer than planned, tell the customer within 7 days of the arrival at the repair centre.
Offer a loan phone in the same message.
Ask the centre for a new date in writing.
