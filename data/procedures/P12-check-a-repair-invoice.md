+++
id = "P12"
title = "Check a repair invoice"
owner = "Finance"
version = 4
reviewed = 2025-01-30

[[rule]]
id = "P12-R1"
ask = "What hourly labour rate was paid?"
type = "money"
must = "at most"
value = 45
unit = "EUR"
text = "€45"

[[rule]]
id = "P12-R2"
ask = "Who approved the invoice?"
type = "choice"
must = "exactly"
value = "finance"
text = "Finance approves"
options = { finance = "Finance", operations = "Operations or a team lead" }
+++

# Check a repair invoice

Pay a labour rate of up to €45 per hour.
Finance approves every invoice before it is paid.
Send an invoice back when the ticket number is missing.
