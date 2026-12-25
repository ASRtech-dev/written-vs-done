+++
id = "P20"
title = "Smartwatch claims"
owner = "Claims Operations"
version = 3
reviewed = 2025-03-11

[[rule]]
id = "P20-R1"
ask = "How many claims had the customer made this year, including this one, when it was accepted?"
type = "count"
must = "at most"
value = 2
unit = "claims"
text = "two claims"

[[rule]]
id = "P20-R2"
ask = "What was the value of the voucher the customer got for the watch?"
type = "money"
must = "exactly"
value = 150
unit = "EUR"
text = "€150 voucher"
+++

# Smartwatch claims

Accept up to two claims per customer and year for a smartwatch.
We do not repair watches: send a €150 voucher.
Ask the customer to recycle the old one.
