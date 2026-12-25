+++
id = "P09"
title = "Water damage"
owner = "Claims Operations"
version = 2
reviewed = 2025-04-22

[[rule]]
id = "P09-R1"
ask = "What was the cost of the repair that was approved?"
type = "money"
must = "at most"
value = 300
unit = "EUR"
text = "€300"

[[rule]]
id = "P09-R2"
ask = "Where was the device opened?"
type = "choice"
must = "exactly"
value = "centre"
text = "at the repair centre"
options = { centre = "at the repair centre", shop = "at a shop or a courier point" }
+++

# Water damage

Approve a repair up to €300; above that, replace the device.
Exception: foldable phones may be repaired up to €450.
The device is opened only at the repair centre.
