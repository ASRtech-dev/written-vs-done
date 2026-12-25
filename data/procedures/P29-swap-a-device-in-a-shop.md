+++
id = "P29"
title = "Swap a device in a shop"
owner = "Partner Management"
version = 2
reviewed = 2025-07-08

[[rule]]
id = "P29-R1"
ask = "What did the customer show to pick up the device?"
type = "choice"
must = "exactly"
value = "id"
text = "an ID card"
options = { id = "an ID card or passport", order = "only the order confirmation or nothing" }
short = { order = "no ID card" }

[[rule]]
id = "P29-R2"
ask = "How long was the swap voucher valid?"
type = "time"
must = "exactly"
value = 30
unit = "days"
text = "30 days"
+++

# Swap a device in a shop

The customer shows an ID card to pick up the new device.
The swap voucher is valid for 30 days.
The shop keeps the old device and sends it to us once a week.
