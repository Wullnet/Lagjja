-- Lagjja: databaza D1 (Cloudflare). Pa llogari: çdo pajisje identifikohet me një ID anonime
-- që ruhet si hash (SHA-256 me kripë sekrete), pa emër, email apo IP.

CREATE TABLE IF NOT EXISTS votes (          -- 👍/👎 për projektin
  project TEXT NOT NULL,
  device  TEXT NOT NULL,
  v       INTEGER NOT NULL CHECK (v IN (-1, 1)),
  ts      INTEGER NOT NULL,
  PRIMARY KEY (project, device)
);

CREATE TABLE IF NOT EXISTS field (          -- "Çka sheh në terren"
  project TEXT NOT NULL,
  device  TEXT NOT NULL,
  k       TEXT NOT NULL CHECK (k IN ('nuk', 'po', 'kryer')),
  ts      INTEGER NOT NULL,
  PRIMARY KEY (project, device)
);

CREATE TABLE IF NOT EXISTS posts (          -- postimet e komunitetit
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  hood    TEXT NOT NULL,
  scope   TEXT NOT NULL CHECK (scope IN ('lagje', 'qytet')),
  cat     TEXT NOT NULL,
  body    TEXT NOT NULL CHECK (length(body) BETWEEN 3 AND 500),
  device  TEXT NOT NULL,
  ts      INTEGER NOT NULL,
  exp     INTEGER NOT NULL,                 -- fshihet automatikisht pas kësaj kohe
  flags   INTEGER NOT NULL DEFAULT 0,
  hidden  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS posts_hood ON posts (hood, hidden, ts DESC);
CREATE INDEX IF NOT EXISTS posts_city ON posts (scope, hidden, ts DESC);

CREATE TABLE IF NOT EXISTS comments (       -- komentet (te postimet ose te projektet)
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  target  TEXT NOT NULL,                    -- "p:<postId>" ose "j:<projectId>"
  body    TEXT NOT NULL CHECK (length(body) BETWEEN 1 AND 280),
  device  TEXT NOT NULL,
  ts      INTEGER NOT NULL,
  flags   INTEGER NOT NULL DEFAULT 0,
  hidden  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS comments_target ON comments (target, hidden, ts DESC);

CREATE TABLE IF NOT EXISTS flags (          -- "Raporto": një raportim për pajisje
  item    TEXT NOT NULL,                    -- "post:<id>" ose "comment:<id>"
  device  TEXT NOT NULL,
  ts      INTEGER NOT NULL,
  PRIMARY KEY (item, device)
);

CREATE TABLE IF NOT EXISTS reports (        -- raportimet e problemeve në lagje
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  hood    TEXT NOT NULL,
  cat     TEXT NOT NULL,
  body    TEXT NOT NULL CHECK (length(body) <= 500),
  lat     REAL,
  lon     REAL,
  device  TEXT NOT NULL,
  ts      INTEGER NOT NULL,
  hidden  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS reports_hood ON reports (hood, hidden, ts DESC);

CREATE TABLE IF NOT EXISTS limits (         -- kufijtë ditorë për pajisje
  device  TEXT NOT NULL,
  day     TEXT NOT NULL,
  kind    TEXT NOT NULL,
  n       INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (device, day, kind)
);

CREATE TABLE IF NOT EXISTS news (           -- titujt e lajmeve (vetëm titull, burim, datë, lidhje)
  u       TEXT PRIMARY KEY,
  t       TEXT NOT NULL,
  s       TEXT NOT NULL,
  z       INTEGER NOT NULL,                 -- 1 = njoftim zyrtar i Komunës, 0 = media
  d       TEXT NOT NULL,                    -- data (YYYY-MM-DD, ora e Kosovës)
  h       TEXT NOT NULL,                    -- ora (HH:MM)
  ts      INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS news_ts ON news (ts DESC);

CREATE TABLE IF NOT EXISTS air (            -- ajri në Prishtinë nga IQAir (një rresht, rifreskohet çdo 30 min)
  id   INTEGER PRIMARY KEY,
  at   INTEGER NOT NULL,
  data TEXT NOT NULL
);
