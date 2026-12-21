-- Tie grading writes to the one request that won the submission race.
ALTER TABLE attempts ADD COLUMN receipt TEXT;
CREATE UNIQUE INDEX attempt_receipts ON attempts(receipt) WHERE receipt IS NOT NULL;
