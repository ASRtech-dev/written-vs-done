-- How often does the work differ from the text, and who does it?
CREATE VIEW rule_summary AS
SELECT
  r.rule,
  SUM(r.result <> 'exception')                                    AS relevant,
  SUM(r.result = 'differs')                                       AS differs,
  SUM(r.result = 'exception')                                     AS exceptions,
  COUNT(DISTINCT CASE WHEN r.result = 'differs' THEN t.agent END) AS agents,
  MIN(CASE WHEN r.result = 'differs' THEN t.closed END)           AS first_seen,
  MAX(CASE WHEN r.result = 'differs' THEN t.closed END)           AS last_seen
FROM readings r
JOIN tickets t ON t.id = r.ticket
GROUP BY r.rule;

-- Most of the team works differently: the document is probably old.
-- Only a few cases differ: the document is probably right and somebody needs help.
CREATE VIEW findings AS
SELECT
  s.*,
  ROUND(1.0 * s.differs / s.relevant, 2) AS share,
  CASE WHEN 1.0 * s.differs / s.relevant >= 0.6 AND s.agents >= 3 THEN 'document' ELSE 'practice' END AS probably,
  p.id AS procedure, p.title, p.owner, p.version, p.reviewed, u.says
FROM rule_summary s
JOIN rules u ON u.id = s.rule
JOIN procedures p ON p.id = u.procedure
WHERE s.differs > 0
ORDER BY share DESC, s.differs DESC, s.rule;
