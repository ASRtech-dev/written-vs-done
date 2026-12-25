CREATE TABLE procedures (id TEXT PRIMARY KEY, title TEXT, owner TEXT, version INTEGER, reviewed TEXT);
CREATE TABLE rules (id TEXT PRIMARY KEY, procedure TEXT REFERENCES procedures(id), says TEXT);
CREATE TABLE tickets (id TEXT PRIMARY KEY, procedure TEXT REFERENCES procedures(id), agent TEXT, closed TEXT, note TEXT);

-- One row per ticket and rule. result: follows, differs or exception.
CREATE TABLE readings (
  ticket TEXT REFERENCES tickets(id), rule TEXT REFERENCES rules(id),
  value TEXT, result TEXT CHECK (result IN ('follows', 'differs', 'exception')), quote TEXT,
  PRIMARY KEY (ticket, rule)
);
