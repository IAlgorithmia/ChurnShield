import sqlite3
from pathlib import Path

db_path = Path("prisma/dev.db")
db_path.parent.mkdir(parents=True, exist_ok=True)

schema = """
PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS AuditEvent;
DROP TABLE IF EXISTS RetrainingRun;
DROP TABLE IF EXISTS Action;
DROP TABLE IF EXISTS Recommendation;
DROP TABLE IF EXISTS Explanation;
DROP TABLE IF EXISTS Score;
DROP TABLE IF EXISTS ScoringRun;
DROP TABLE IF EXISTS FeatureSnapshot;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS Dataset;
DROP TABLE IF EXISTS ModelVersion;
DROP TABLE IF EXISTS User;
DROP TABLE IF EXISTS Organization;

CREATE TABLE Organization (
  id TEXT PRIMARY KEY NOT NULL,
  name TEXT NOT NULL,
  createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE User (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  passwordHash TEXT,
  role TEXT NOT NULL,
  FOREIGN KEY (organizationId) REFERENCES Organization(id)
);

CREATE TABLE Dataset (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  name TEXT NOT NULL,
  status TEXT NOT NULL,
  rowCount INTEGER NOT NULL,
  uploadedById TEXT NOT NULL,
  createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (uploadedById) REFERENCES User(id)
);

CREATE TABLE Customer (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  externalId TEXT NOT NULL,
  name TEXT NOT NULL,
  segment TEXT NOT NULL,
  ownerId TEXT,
  mrr REAL NOT NULL,
  status TEXT NOT NULL,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (ownerId) REFERENCES User(id)
);

CREATE TABLE FeatureSnapshot (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  datasetId TEXT NOT NULL,
  customerId TEXT NOT NULL,
  snapshotMonth TEXT NOT NULL,
  usage30d INTEGER NOT NULL,
  usageDeltaPct REAL NOT NULL,
  supportTickets30d INTEGER NOT NULL,
  nps INTEGER,
  tenureMonths INTEGER NOT NULL,
  paymentFailures90d INTEGER NOT NULL,
  FOREIGN KEY (datasetId) REFERENCES Dataset(id),
  FOREIGN KEY (customerId) REFERENCES Customer(id)
);

CREATE TABLE ModelVersion (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  version TEXT NOT NULL,
  samplingStrategy TEXT NOT NULL,
  lossStrategy TEXT NOT NULL,
  minAccuracy REAL NOT NULL,
  createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organizationId) REFERENCES Organization(id)
);

CREATE TABLE ScoringRun (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  datasetId TEXT NOT NULL,
  modelVersionId TEXT NOT NULL,
  status TEXT NOT NULL,
  scoredAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (datasetId) REFERENCES Dataset(id),
  FOREIGN KEY (modelVersionId) REFERENCES ModelVersion(id)
);

CREATE TABLE Score (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  scoringRunId TEXT NOT NULL,
  customerId TEXT NOT NULL,
  churnProbability REAL NOT NULL,
  riskTier TEXT NOT NULL,
  isTopRisk BOOLEAN NOT NULL,
  confidence REAL NOT NULL,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (scoringRunId) REFERENCES ScoringRun(id),
  FOREIGN KEY (customerId) REFERENCES Customer(id)
);

CREATE TABLE Explanation (
  id TEXT PRIMARY KEY NOT NULL,
  scoreId TEXT NOT NULL,
  feature TEXT NOT NULL,
  direction TEXT NOT NULL,
  magnitude REAL NOT NULL,
  summary TEXT NOT NULL,
  FOREIGN KEY (scoreId) REFERENCES Score(id)
);

CREATE TABLE Recommendation (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  scoreId TEXT NOT NULL,
  customerId TEXT NOT NULL,
  product TEXT NOT NULL,
  score REAL NOT NULL,
  rulesFired TEXT NOT NULL,
  status TEXT NOT NULL,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (scoreId) REFERENCES Score(id),
  FOREIGN KEY (customerId) REFERENCES Customer(id)
);

CREATE TABLE Action (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  customerId TEXT NOT NULL,
  ownerId TEXT NOT NULL,
  type TEXT NOT NULL,
  status TEXT NOT NULL,
  title TEXT NOT NULL,
  dueDate DATETIME,
  outcome TEXT,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (customerId) REFERENCES Customer(id),
  FOREIGN KEY (ownerId) REFERENCES User(id)
);

CREATE TABLE RetrainingRun (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  modelVersionId TEXT NOT NULL,
  trainWindowStart TEXT NOT NULL,
  trainWindowEnd TEXT NOT NULL,
  validationWindowStart TEXT NOT NULL,
  validationWindowEnd TEXT NOT NULL,
  accuracy REAL NOT NULL,
  precision REAL NOT NULL,
  recall REAL NOT NULL,
  prAuc REAL NOT NULL,
  passedAccuracyFloor BOOLEAN NOT NULL,
  status TEXT NOT NULL,
  currentStep TEXT NOT NULL DEFAULT 'completed',
  progress REAL NOT NULL DEFAULT 100.0,
  logs TEXT NOT NULL DEFAULT '',
  createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (modelVersionId) REFERENCES ModelVersion(id)
);

CREATE TABLE AuditEvent (
  id TEXT PRIMARY KEY NOT NULL,
  organizationId TEXT NOT NULL,
  actorId TEXT,
  eventType TEXT NOT NULL,
  entityType TEXT NOT NULL,
  entityId TEXT NOT NULL,
  metadata TEXT NOT NULL,
  createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (organizationId) REFERENCES Organization(id),
  FOREIGN KEY (actorId) REFERENCES User(id)
);

CREATE INDEX User_organizationId_idx ON User(organizationId);
CREATE INDEX Dataset_organizationId_createdAt_idx ON Dataset(organizationId, createdAt);
CREATE UNIQUE INDEX Customer_organizationId_externalId_key ON Customer(organizationId, externalId);
CREATE INDEX Customer_organizationId_segment_idx ON Customer(organizationId, segment);
CREATE INDEX Customer_ownerId_idx ON Customer(ownerId);
CREATE UNIQUE INDEX FeatureSnapshot_customerId_snapshotMonth_key ON FeatureSnapshot(customerId, snapshotMonth);
CREATE INDEX FeatureSnapshot_organizationId_snapshotMonth_idx ON FeatureSnapshot(organizationId, snapshotMonth);
CREATE INDEX ModelVersion_organizationId_createdAt_idx ON ModelVersion(organizationId, createdAt);
CREATE INDEX ScoringRun_organizationId_scoredAt_idx ON ScoringRun(organizationId, scoredAt);
CREATE INDEX Score_organizationId_scoringRunId_churnProbability_idx ON Score(organizationId, scoringRunId, churnProbability);
CREATE INDEX Score_customerId_idx ON Score(customerId);
CREATE INDEX Explanation_scoreId_idx ON Explanation(scoreId);
CREATE INDEX Recommendation_organizationId_score_idx ON Recommendation(organizationId, score);
CREATE INDEX Recommendation_customerId_idx ON Recommendation(customerId);
CREATE INDEX Action_organizationId_status_dueDate_idx ON Action(organizationId, status, dueDate);
CREATE INDEX Action_ownerId_idx ON Action(ownerId);
CREATE INDEX RetrainingRun_organizationId_validationWindowEnd_idx ON RetrainingRun(organizationId, validationWindowEnd);
CREATE INDEX AuditEvent_organizationId_createdAt_idx ON AuditEvent(organizationId, createdAt);
CREATE INDEX AuditEvent_entityType_entityId_idx ON AuditEvent(entityType, entityId);

PRAGMA foreign_keys = ON;
"""

with sqlite3.connect(db_path) as connection:
    connection.executescript(schema)

print(f"Bootstrapped SQLite schema at {db_path}")
