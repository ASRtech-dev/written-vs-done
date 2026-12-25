+++
id = "P01"
title = "Report a broken screen"
owner = "Customer Care"
version = 2
reviewed = 2025-03-04

[[rule]]
id = "P01-R1"
ask = "How many photos of the damage did the customer send?"
type = "count"
must = "at least"
value = 2
unit = "photos"
text = "two photos"

[[rule]]
id = "P01-R2"
ask = "How long after the report did the customer get a first answer?"
type = "time"
must = "at most"
value = 24
unit = "hours"
text = "24 hours"
+++

# Report a broken screen

Ask the customer for at least two photos: one of the screen and one of the back with the serial number.
Send a first answer within 24 hours of the report.
If a photo is blurred, ask again before you open the claim.
