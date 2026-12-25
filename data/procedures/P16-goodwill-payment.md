+++
id = "P16"
title = "Goodwill payment"
owner = "Quality"
version = 3
reviewed = 2025-04-09

[[rule]]
id = "P16-R1"
ask = "How much goodwill did the agent pay without asking for approval, or in total?"
type = "money"
must = "at most"
value = 30
unit = "EUR"
text = "€30"

[[rule]]
id = "P16-R2"
ask = "Who approved the goodwill payment?"
type = "choice"
must = "exactly"
value = "lead"
text = "A team lead approves"
options = { lead = "a team lead", agent = "nobody: the agent decided alone" }
+++

# Goodwill payment

Pay up to €30 as goodwill.
A team lead approves every payment.
Exception: in the weeks of a service incident with a code, the limit is €60.
