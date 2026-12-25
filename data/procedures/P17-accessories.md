+++
id = "P17"
title = "Accessories"
owner = "Claims Operations"
version = 2
reviewed = 2025-02-19

[[rule]]
id = "P17-R1"
ask = "How much was paid for the accessory?"
type = "money"
must = "at most"
value = 80
unit = "EUR"
text = "€80"

[[rule]]
id = "P17-R2"
ask = "What proof of purchase was accepted?"
type = "choice"
must = "exactly"
value = "receipt"
text = "the receipt"
options = { receipt = "the receipt or invoice", statement = "a bank or card statement" }
short = { statement = "a bank statement" }
instead = { statement = "the receipt or a bank statement" }
+++

# Accessories

Pay up to €80 for a stolen or broken accessory.
Ask for the receipt.
Cases and chargers count as accessories; headphones have their own policy.
