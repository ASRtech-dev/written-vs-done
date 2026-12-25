+++
id = "P23"
title = "Device returned without a fault"
owner = "Partner Management"
version = 3
reviewed = 2025-04-15

[[rule]]
id = "P23-R1"
ask = "How much was the inspection fee?"
type = "money"
must = "exactly"
value = 15
unit = "EUR"
text = "€15"

[[rule]]
id = "P23-R2"
ask = "How long did it take to send the device back?"
type = "time"
must = "at most"
value = 4
unit = "working days"
text = "4 working days"
+++

# Device returned without a fault

If the repair centre finds no fault, charge an inspection fee of €15.
Exception: the first time, the customer pays nothing.
Send the device back within 4 working days.
