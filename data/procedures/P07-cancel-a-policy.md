+++
id = "P07"
title = "Cancel a policy"
owner = "Customer Care"
version = 5
reviewed = 2025-01-08

[[rule]]
id = "P07-R1"
ask = "How many days after the purchase did the customer cancel and still get a full refund?"
type = "time"
must = "at most"
value = 14
unit = "days"
text = "14 days"

[[rule]]
id = "P07-R2"
ask = "How was the cancellation confirmed?"
type = "choice"
must = "exactly"
value = "email"
text = "by email"
options = { email = "by email", phone = "only by phone", letter = "by letter" }
+++

# Cancel a policy

A customer who cancels up to 14 days after the purchase gets a full refund.
After that, refund only the unused months.
Confirm the cancellation by email on the same day.
