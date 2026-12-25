+++
id = "P06"
title = "Refund the excess"
owner = "Finance"
version = 2
reviewed = 2025-06-10

[[rule]]
id = "P06-R1"
ask = "How long did it take from the decision until the refund was paid?"
type = "time"
must = "at most"
value = 10
unit = "days"
text = "10 days"

[[rule]]
id = "P06-R2"
ask = "How was the excess refunded?"
type = "choice"
must = "exactly"
value = "original"
text = "original payment method"
options = { original = "to the same card or account the customer paid with", voucher = "with a voucher", other = "to a different account" }
short = { voucher = "with a voucher" }
+++

# Refund the excess

If a claim is rejected, refund the excess within 10 days of the decision.
Use the original payment method.
Tell the customer which name will appear on the bank statement.
