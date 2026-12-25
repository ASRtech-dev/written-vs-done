+++
id = "P28"
title = "Customer charged twice"
owner = "Finance"
version = 3
reviewed = 2025-01-16

[[rule]]
id = "P28-R1"
ask = "How long did it take to pay back the second charge?"
type = "time"
must = "at most"
value = 3
unit = "working days"
text = "3 working days"

[[rule]]
id = "P28-R2"
ask = "How was the customer told about the refund?"
type = "choice"
must = "exactly"
value = "sms"
text = "by SMS"
options = { sms = "by SMS", email = "by email" }
instead = { email = "by email" }
+++

# Customer charged twice

Pay back the second charge within 3 working days.
Tell the customer by SMS when the money is on its way.
Report the case to Finance every Friday.
