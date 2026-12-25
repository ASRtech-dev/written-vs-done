+++
id = "P25"
title = "Claims from abroad"
owner = "Claims Operations"
version = 3
reviewed = 2025-05-20

[[rule]]
id = "P25-R1"
ask = "How long had the customer been abroad when the claim was accepted?"
type = "time"
must = "at most"
value = 60
unit = "days"
text = "60 days"

[[rule]]
id = "P25-R2"
ask = "How much was paid back for a repair abroad?"
type = "money"
must = "at most"
value = 200
unit = "EUR"
text = "€200"
+++

# Claims from abroad

The policy covers the first 60 days abroad.
Pay back a repair made abroad up to €200.
Exception: outside the European Union the limit is €350.
