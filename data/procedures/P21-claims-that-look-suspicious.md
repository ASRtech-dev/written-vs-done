+++
id = "P21"
title = "Claims that look suspicious"
owner = "Fraud"
version = 5
reviewed = 2025-01-27

[[rule]]
id = "P21-R1"
ask = "What did we ask the customer for?"
type = "choice"
must = "exactly"
value = "purchase"
text = "proof of purchase"
options = { purchase = "proof of purchase", nothing = "nothing: the claim went to the review without documents" }

[[rule]]
id = "P21-R2"
ask = "How long did the fraud team take to answer?"
type = "time"
must = "at most"
value = 3
unit = "working days"
text = "3 working days"
+++

# Claims that look suspicious

When a claim looks suspicious, ask for proof of purchase and send it to the fraud team.
The fraud team answers within 3 working days.
Do not tell the customer that the claim is under review for fraud.
