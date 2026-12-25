+++
id = "P10"
title = "Lost parcel"
owner = "Logistics"
version = 2
reviewed = 2025-03-18

[[rule]]
id = "P10-R1"
ask = "How long after the planned delivery was the search opened with the courier?"
type = "time"
must = "at least"
value = 5
unit = "days"
text = "5 days"

[[rule]]
id = "P10-R2"
ask = "What was the value of the voucher the customer got for the wait?"
type = "money"
must = "exactly"
value = 20
unit = "EUR"
text = "€20 voucher"
+++

# Lost parcel

Wait 5 days after the planned delivery before you open a search with the courier.
Give the customer a €20 voucher for the wait.
Send a replacement when the courier confirms the loss.
