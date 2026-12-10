-- RollSense canonical schema (SQLite)
-- Run with: sqlite3 data/rollsense.db < schema.sql
-- Conventions: text UUIDv7 ids, ISO-8601 UTC text timestamps, INTEGER booleans, text JSON.
-- Deliberately portable: no STRICT tables, generated columns or SQLite-only triggers.

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA busy_timeout = 5000;

-- ---------------------------------------------------------------------------
-- Controlled vocabularies
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS styles (
  id   TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE CHECK (code IN ('ANY','BJJ','JUDO','SAMBO','CATCH','LUTA_LIVRE','KYOKUSHIN','MUAY_THAI','WRESTLING')),
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rule_sets (
  id   TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE CHECK (code IN ('GENERAL','IBJJF_GI','IBJJF_NOGI','ADCC','ACADEMY','ACBJJ_BATTLE','IJF','MUAY_THAI')),
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mechanics (
  id   TEXT PRIMARY KEY,
  code TEXT NOT NULL UNIQUE CHECK (code IN (
         'JOINT_LOCK','CHOKE','THROW','SWEEP','PIN','PASS','ESCAPE',
         'TAKEDOWN','LEG_LOCK','CONTROL','SUBMISSION','TRANSITION',
         'STRIKE','PUNCH','KICK','KNEE','ELBOW','CLINCH')),
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS belts (
  id         TEXT PRIMARY KEY,
  code       TEXT NOT NULL UNIQUE CHECK (code IN ('WHITE','BLUE','PURPLE','BROWN','BLACK','RED')),
  order_index INTEGER NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS sources (
  id           TEXT PRIMARY KEY,
  kind         TEXT NOT NULL CHECK (kind IN ('WIKI','GITHUB','RULEBOOK','COMMUNITY','YOUTUBE','LLM','HUMAN')),
  url          TEXT,
  title        TEXT NOT NULL,
  publisher    TEXT,
  retrieved_at TEXT NOT NULL,
  license      TEXT,
  robots_ok    INTEGER NOT NULL DEFAULT 1 CHECK (robots_ok IN (0,1)),
  notes        TEXT
);

-- ---------------------------------------------------------------------------
-- States (Vue Flow nodes)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS positions (
  id              TEXT PRIMARY KEY,
  slug            TEXT NOT NULL UNIQUE,
  canonical_name  TEXT NOT NULL,
  category        TEXT NOT NULL CHECK (category IN (
                    'STANDING','CLINCH','GUARD','OPEN_GUARD','HALF_GUARD',
                    'SIDE_CONTROL','MOUNT','BACK','TURTLE','SUBMISSION',
                    'FLOOR','BREAKDOWN','SCRAMBLE','OTHER')),
  description     TEXT NOT NULL DEFAULT '',
  default_context TEXT NOT NULL DEFAULT 'BOTH' CHECK (default_context IN ('GI','NOGI','BOTH')),
  created_at      TEXT NOT NULL,
  updated_at      TEXT NOT NULL,
  deleted_at      TEXT
);
CREATE INDEX IF NOT EXISTS idx_positions_category ON positions(category);

CREATE TABLE IF NOT EXISTS position_aliases (
  id          TEXT PRIMARY KEY,
  position_id TEXT NOT NULL REFERENCES positions(id) ON DELETE CASCADE,
  alias       TEXT NOT NULL,
  alias_norm  TEXT NOT NULL,
  language    TEXT NOT NULL CHECK (language IN ('en','pt','ja','ru','es','fr','th')),
  style_id    TEXT NOT NULL REFERENCES styles(id),
  source_id   TEXT REFERENCES sources(id),
  created_at  TEXT NOT NULL,
  UNIQUE (position_id, alias_norm, language, style_id)
);
CREATE INDEX IF NOT EXISTS idx_position_alias_norm ON position_aliases(alias_norm);

-- ---------------------------------------------------------------------------
-- Moves and their identity
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS techniques (
  id             TEXT PRIMARY KEY,
  slug           TEXT NOT NULL UNIQUE,
  canonical_name TEXT NOT NULL,
  summary        TEXT NOT NULL DEFAULT '',
  description_md TEXT NOT NULL DEFAULT '',
  difficulty     TEXT NOT NULL DEFAULT 'BEGINNER'
                   CHECK (difficulty IN ('BEGINNER','INTERMEDIATE','ADVANCED')),
  risk_level     TEXT NOT NULL DEFAULT 'MEDIUM'
                   CHECK (risk_level IN ('LOW','MEDIUM','HIGH')),
  status         TEXT NOT NULL DEFAULT 'DRAFT'
                   CHECK (status IN ('DRAFT','REVIEWED','CANONICAL','DEPRECATED')),
  created_at     TEXT NOT NULL,
  updated_at     TEXT NOT NULL,
  deleted_at     TEXT
);
CREATE INDEX IF NOT EXISTS idx_techniques_status ON techniques(status);

CREATE TABLE IF NOT EXISTS technique_aliases (
  id           TEXT PRIMARY KEY,
  technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  alias        TEXT NOT NULL,
  alias_norm   TEXT NOT NULL,
  language     TEXT NOT NULL CHECK (language IN ('en','pt','ja','ru','es','fr','th')),
  style_id     TEXT NOT NULL REFERENCES styles(id),
  is_primary   INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  source_id    TEXT REFERENCES sources(id),
  created_at   TEXT NOT NULL,
  UNIQUE (technique_id, alias_norm, language, style_id)
);
CREATE INDEX IF NOT EXISTS idx_technique_alias_norm ON technique_aliases(alias_norm);

CREATE TABLE IF NOT EXISTS steps (
  id           TEXT PRIMARY KEY,
  technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  ordinal      INTEGER NOT NULL CHECK (ordinal > 0),
  text_md      TEXT NOT NULL,
  source_id    TEXT REFERENCES sources(id),
  UNIQUE (technique_id, ordinal)
);

-- ---------------------------------------------------------------------------
-- Typed taxonomy (many-to-many, never nullable columns on techniques)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS technique_styles (
  technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  style_id     TEXT NOT NULL REFERENCES styles(id),
  is_primary   INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  PRIMARY KEY (technique_id, style_id)
);

CREATE TABLE IF NOT EXISTS technique_rule_sets (
  technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  rule_set_id  TEXT NOT NULL REFERENCES rule_sets(id),
  legality     TEXT NOT NULL CHECK (legality IN ('LEGAL','ILLEGAL','RESTRICTED')),
  min_belt_id  TEXT REFERENCES belts(id),
  notes        TEXT,
  PRIMARY KEY (technique_id, rule_set_id)
);

CREATE TABLE IF NOT EXISTS technique_mechanics (
  technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  mechanic_id  TEXT NOT NULL REFERENCES mechanics(id),
  PRIMARY KEY (technique_id, mechanic_id)
);
CREATE INDEX IF NOT EXISTS idx_tech_mechanics_on_mechanic ON technique_mechanics(mechanic_id);

-- ---------------------------------------------------------------------------
-- Graph: positions as nodes, techniques as typed edges
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS transitions (
  id                TEXT PRIMARY KEY,
  technique_id      TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  from_position_id  TEXT NOT NULL REFERENCES positions(id),
  to_position_id    TEXT NOT NULL REFERENCES positions(id),
  type              TEXT NOT NULL CHECK (type IN (
                      'SWEEP','PASS','SUBMISSION','ESCAPE','TAKEDOWN',
                      'THROW','RECOVERY','TRANSITION','PIN')),
  is_primary        INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  notes             TEXT,
  created_at        TEXT NOT NULL,
  updated_at        TEXT NOT NULL,
  UNIQUE (technique_id, from_position_id, to_position_id, type),
  CHECK (from_position_id <> to_position_id OR type = 'SUBMISSION')
);
CREATE INDEX IF NOT EXISTS idx_transitions_from ON transitions(from_position_id, type);
CREATE INDEX IF NOT EXISTS idx_transitions_to   ON transitions(to_position_id, type);
CREATE INDEX IF NOT EXISTS idx_transitions_pair ON transitions(from_position_id, to_position_id);

CREATE TABLE IF NOT EXISTS technique_links (
  id                TEXT PRIMARY KEY,
  from_technique_id TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  to_technique_id   TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  relation          TEXT NOT NULL CHECK (relation IN (
                      'LEADS_TO','FOLLOW_UP','COUNTERED_BY','VARIATION_OF','REQUIRES')),
  weight            REAL NOT NULL DEFAULT 1.0 CHECK (weight >= 0 AND weight <= 1),
  notes             TEXT,
  UNIQUE (from_technique_id, to_technique_id, relation),
  CHECK (from_technique_id <> to_technique_id)
);
CREATE INDEX IF NOT EXISTS idx_tech_links_from ON technique_links(from_technique_id, relation);
CREATE INDEX IF NOT EXISTS idx_tech_links_to   ON technique_links(to_technique_id, relation);

-- ---------------------------------------------------------------------------
-- Media (IDs only, never bytes)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS video_references (
  id               TEXT PRIMARY KEY,
  technique_id     TEXT NOT NULL REFERENCES techniques(id) ON DELETE CASCADE,
  provider         TEXT NOT NULL DEFAULT 'YOUTUBE' CHECK (provider = 'YOUTUBE'),
  external_id      TEXT NOT NULL,
  title            TEXT NOT NULL DEFAULT '',
  channel_name     TEXT NOT NULL DEFAULT '',
  start_seconds    INTEGER NOT NULL DEFAULT 0 CHECK (start_seconds >= 0),
  duration_seconds INTEGER,
  language         TEXT,
  thumbnail_url    TEXT,
  is_primary       INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
  verified_at      TEXT,
  source_id        TEXT REFERENCES sources(id),
  UNIQUE (provider, external_id, technique_id)
);
CREATE INDEX IF NOT EXISTS idx_video_technique ON video_references(technique_id, is_primary);

-- ---------------------------------------------------------------------------
-- Provenance, pipeline state and fallback search
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS raw_items (
  id              TEXT PRIMARY KEY,
  run_id          TEXT NOT NULL REFERENCES pipeline_runs(id) ON DELETE CASCADE,
  source_id       TEXT NOT NULL REFERENCES sources(id),
  external_key    TEXT NOT NULL,
  content_hash    TEXT NOT NULL UNIQUE,
  raw_json        TEXT NOT NULL,
  normalized_json TEXT,
  status          TEXT NOT NULL DEFAULT 'RAW'
                    CHECK (status IN ('RAW','PARSED','NORMALIZED','REJECTED','PROMOTED')),
  created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
  id          TEXT PRIMARY KEY,
  source_id   TEXT NOT NULL REFERENCES sources(id),
  started_at  TEXT NOT NULL,
  finished_at TEXT,
  status      TEXT NOT NULL CHECK (status IN ('RUNNING','SUCCEEDED','FAILED','CANCELLED')),
  cursor      TEXT,
  stats_json  TEXT NOT NULL DEFAULT '{}',
  error_text  TEXT
);

CREATE TABLE IF NOT EXISTS source_claims (
  id           TEXT PRIMARY KEY,
  claim_hash   TEXT NOT NULL UNIQUE,
  entity_type  TEXT NOT NULL CHECK (entity_type IN (
                 'TECHNIQUE','POSITION','ALIAS','TRANSITION','STEP','VIDEO','RULE_SET')),
  entity_id    TEXT,
  field        TEXT NOT NULL,
  value_json   TEXT NOT NULL,
  source_id    TEXT NOT NULL REFERENCES sources(id),
  extracted_by TEXT NOT NULL CHECK (extracted_by IN ('SCRAPER','LLM','HUMAN','COMMUNITY')),
  confidence   REAL NOT NULL DEFAULT 0.5 CHECK (confidence >= 0 AND confidence <= 1),
  status       TEXT NOT NULL DEFAULT 'NEEDS_REVIEW'
                 CHECK (status IN ('NEEDS_REVIEW','APPROVED','REJECTED','SUPERSEDED')),
  reviewed_by  TEXT,
  reviewed_at  TEXT,
  created_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_claims_review ON source_claims(status, created_at);

CREATE VIRTUAL TABLE IF NOT EXISTS technique_fts USING fts5(
  technique_id UNINDEXED,
  canonical_name,
  aliases,
  summary,
  tokenize = 'unicode61 remove_diacritics 2'
);

-- ---------------------------------------------------------------------------
-- Operations: search sync, contributions, audit
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS search_outbox (
  id           TEXT PRIMARY KEY,
  entity_type  TEXT NOT NULL CHECK (entity_type IN ('TECHNIQUE','POSITION')),
  entity_id    TEXT NOT NULL,
  op           TEXT NOT NULL CHECK (op IN ('UPSERT','DELETE')),
  version      INTEGER NOT NULL CHECK (version > 0),
  payload_json TEXT,
  attempts     INTEGER NOT NULL DEFAULT 0,
  last_error   TEXT,
  processed_at TEXT,
  created_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_outbox_pending ON search_outbox(processed_at, created_at);

CREATE TABLE IF NOT EXISTS users (
  id            TEXT PRIMARY KEY,
  email         TEXT NOT NULL UNIQUE,
  display_name  TEXT NOT NULL,
  password_hash TEXT,
  role          TEXT NOT NULL DEFAULT 'READER'
                  CHECK (role IN ('READER','CONTRIBUTOR','EDITOR','MODERATOR','ADMIN')),
  created_at    TEXT NOT NULL,
  banned_at     TEXT
);

-- Sessions are stateless signed tokens, so sign-out needs an explicit deny
-- list. Rows are pruned once the token they revoke has expired anyway.
CREATE TABLE IF NOT EXISTS revoked_sessions (
  jti         TEXT PRIMARY KEY,
  expires_at  INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_revoked_sessions_exp ON revoked_sessions(expires_at);

CREATE TABLE IF NOT EXISTS contributions (
  id               TEXT PRIMARY KEY,
  user_id          TEXT NOT NULL REFERENCES users(id),
  kind             TEXT NOT NULL CHECK (kind IN (
                     'NEW_TRANSITION','NEW_VIDEO','NEW_ALIAS','CORRECTION','NEW_TECHNIQUE')),
  payload_json     TEXT NOT NULL,
  idempotency_key  TEXT NOT NULL UNIQUE,
  status           TEXT NOT NULL DEFAULT 'PENDING'
                     CHECK (status IN ('PENDING','APPROVED','REJECTED','DUPLICATE')),
  reviewer_id      TEXT REFERENCES users(id),
  reviewed_at      TEXT,
  note             TEXT,
  created_at       TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_contributions_queue ON contributions(status, created_at);

CREATE TABLE IF NOT EXISTS audit_log (
  id          TEXT PRIMARY KEY,
  actor_id    TEXT,
  actor_type  TEXT NOT NULL CHECK (actor_type IN ('USER','WORKER','SYSTEM')),
  action      TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id   TEXT NOT NULL,
  before_json TEXT,
  after_json  TEXT,
  created_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit_log(entity_type, entity_id, created_at);

-- ---------------------------------------------------------------------------
-- Convenience views
-- ---------------------------------------------------------------------------

CREATE VIEW IF NOT EXISTS v_technique_edges AS
SELECT
  tr.id            AS transition_id,
  tr.type          AS transition_type,
  tr.from_position_id,
  pf.canonical_name AS from_position,
  tr.to_position_id,
  pt.canonical_name AS to_position,
  t.id             AS technique_id,
  t.slug           AS technique_slug,
  t.canonical_name AS technique_name
FROM transitions tr
JOIN techniques t   ON t.id = tr.technique_id
JOIN positions pf   ON pf.id = tr.from_position_id
JOIN positions pt   ON pt.id = tr.to_position_id;

CREATE VIEW IF NOT EXISTS v_alias_lookup AS
SELECT 'TECHNIQUE' AS entity_type, technique_id AS entity_id,
       alias, alias_norm, language, style_id
FROM technique_aliases
UNION ALL
SELECT 'POSITION' AS entity_type, position_id AS entity_id,
       alias, alias_norm, language, style_id
FROM position_aliases;

-- ---------------------------------------------------------------------------
-- Seed vocabularies (full position/technique syllabus seed is a Phase 0 task)
-- ---------------------------------------------------------------------------

INSERT OR IGNORE INTO styles(id, code, name) VALUES
  ('style-any','ANY','Style-agnostic'),
  ('style-bjj','BJJ','Brazilian Jiu-Jitsu'),
  ('style-judo','JUDO','Judo'),
  ('style-sambo','SAMBO','Sambo'),
  ('style-catch','CATCH','Catch Wrestling'),
  ('style-luta','LUTA_LIVRE','Luta Livre'),
  ('style-kyokushin','KYOKUSHIN','Kyokushin Karate'),
  ('style-muay-thai','MUAY_THAI','Muay Thai'),
  ('style-wrestling','WRESTLING','Wrestling');

INSERT OR IGNORE INTO rule_sets(id, code, name) VALUES
  ('rules-general','GENERAL','General / no specific ruleset'),
  ('rules-ibjjf-gi','IBJJF_GI','IBJJF Gi'),
  ('rules-ibjjf-nogi','IBJJF_NOGI','IBJJF No-Gi'),
  ('rules-adcc','ADCC','ADCC'),
  ('rules-academy','ACADEMY','Academy curriculum'),
  ('rules-acbjj-battle','ACBJJ_BATTLE','ACBJJ Battle Jiu-Jitsu (body strikes only)'),
  ('rules-ijf','IJF','International Judo Federation'),
  ('rules-muay-thai','MUAY_THAI','Muay Thai (clinch rules: knees, elbows and sweeps)');

INSERT OR IGNORE INTO mechanics(id, code, name) VALUES
  ('mech-joint','JOINT_LOCK','Joint lock'),
  ('mech-choke','CHOKE','Choke'),
  ('mech-throw','THROW','Throw'),
  ('mech-sweep','SWEEP','Sweep'),
  ('mech-pin','PIN','Pin'),
  ('mech-pass','PASS','Guard pass'),
  ('mech-escape','ESCAPE','Escape'),
  ('mech-takedown','TAKEDOWN','Takedown'),
  ('mech-leglock','LEG_LOCK','Leg lock'),
  ('mech-control','CONTROL','Control'),
  ('mech-submission','SUBMISSION','Submission'),
  ('mech-transition','TRANSITION','Transition'),
  ('mech-strike','STRIKE','Strike'),
  ('mech-punch','PUNCH','Punch'),
  ('mech-kick','KICK','Kick'),
  ('mech-knee','KNEE','Knee strike'),
  ('mech-elbow','ELBOW','Elbow strike'),
  ('mech-clinch','CLINCH','Clinch');

INSERT OR IGNORE INTO belts(id, code, order_index) VALUES
  ('belt-white','WHITE',1), ('belt-blue','BLUE',2), ('belt-purple','PURPLE',3),
  ('belt-brown','BROWN',4), ('belt-black','BLACK',5), ('belt-red','RED',6);
