+++
id = "P27"
title = "Battery replacement"
owner = "Partner Management"
version = 2
reviewed = 2025-03-25

[[rule]]
id = "P27-R1"
ask = "What was the battery health when the replacement was approved?"
type = "percent"
must = "at most"
value = 80
unit = "percent"
text = "80%"

[[rule]]
id = "P27-R2"
ask = "Where was the battery changed?"
type = "choice"
must = "exactly"
value = "shop"
text = "a partner shop"
options = { shop = "at a partner shop", centre = "at the repair centre" }
instead = { centre = "the repair centre" }
+++

# Battery replacement

Replace the battery when its health is 80% or lower.
Exception: a swollen battery is always replaced.
The change is made at a partner shop.
