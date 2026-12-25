+++
id = "P05"
title = "Send a replacement device"
owner = "Logistics"
version = 3
reviewed = 2025-02-27

[[rule]]
id = "P05-R1"
ask = "What kind of device was sent as a replacement?"
type = "choice"
must = "exactly"
value = "refurbished"
text = "refurbished device"
options = { refurbished = "a refurbished device", new = "a brand-new device" }

[[rule]]
id = "P05-R2"
ask = "How long did it take from the approval until the replacement was shipped?"
type = "time"
must = "at most"
value = 5
unit = "working days"
text = "5 working days"
+++

# Send a replacement device

When a repair is not possible, send a refurbished device of the same model.
Ship it within 5 working days of the approval.
Add the return label for the old device.
