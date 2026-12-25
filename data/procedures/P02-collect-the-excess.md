+++
id = "P02"
title = "Collect the excess"
owner = "Claims Operations"
version = 3
reviewed = 2025-02-11

[[rule]]
id = "P02-R1"
ask = "How much excess did the customer pay for the screen repair?"
type = "money"
must = "exactly"
value = 50
unit = "EUR"
text = "€50"

[[rule]]
id = "P02-R2"
ask = "Did the customer pay the excess before or after the courier was booked?"
type = "choice"
must = "exactly"
value = "before"
text = "before the courier is booked"
options = { before = "paid before the courier was booked", after = "paid after the courier was booked, or on delivery" }
+++

# Collect the excess

The excess for a screen repair is €50.
The customer pays it before the courier is booked.
Exception: customers of a partner shop pay the courier on delivery, because the shop has already checked the device.
