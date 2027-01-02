CREATE TABLE IF NOT EXISTS prompt_sync_versions (
  owner TEXT NOT NULL,
  revision INTEGER NOT NULL,
  request_id TEXT NOT NULL,
  data TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(owner,revision),
  UNIQUE(owner,request_id)
);
--> statement-breakpoint
CREATE TABLE IF NOT EXISTS prompt_sync_ops (
  owner TEXT NOT NULL,
  op_id TEXT NOT NULL,
  revision INTEGER NOT NULL,
  PRIMARY KEY(owner,op_id)
);
