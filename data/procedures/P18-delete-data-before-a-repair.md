+++
id = "P18"
title = "Delete data before a repair"
owner = "Data Protection"
version = 4
reviewed = 2025-07-22

[[rule]]
id = "P18-R1"
ask = "How did the customer agree to the deletion of the data?"
type = "choice"
must = "exactly"
value = "written"
text = "written consent"
options = { written = "in writing (email, form or signature)", verbal = "only by voice", none = "no consent was recorded" }
short = { verbal = "only by voice" }

[[rule]]
id = "P18-R2"
ask = "How long after the deletion was the certificate sent?"
type = "time"
must = "at most"
value = 3
unit = "days"
text = "3 days"
+++

# Delete data before a repair

Delete the data on a device only with the written consent of the customer.
Send the deletion certificate within 3 days.
Never keep a copy.
