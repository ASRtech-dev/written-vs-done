+++
id = "P26"
title = "Damage caused by the courier"
owner = "Logistics"
version = 4
reviewed = 2025-02-13

[[rule]]
id = "P26-R1"
ask = "How many photos of the box did we ask for or accept?"
type = "count"
must = "at least"
value = 3
unit = "photos"
text = "three photos"

[[rule]]
id = "P26-R2"
ask = "How long after the delivery was the damage reported to the courier?"
type = "time"
must = "at most"
value = 7
unit = "days"
text = "7 days"
+++

# Damage caused by the courier

Ask the customer for at least three photos of the box.
Report the damage to the courier within 7 days of the delivery.
Keep the box until the case is closed.
