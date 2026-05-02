CREATE TABLE IF NOT EXISTS episodes (
  id              SERIAL PRIMARY KEY,
  episode_number  INT UNIQUE NOT NULL,
  movie_title_fr  TEXT NOT NULL,
  movie_title_orig TEXT,
  movie_year      INT,
  tmdb_id         INT UNIQUE,
  real_story      TEXT,
  script          TEXT,
  shots_json      JSONB,
  video_path      TEXT,
  duration_sec    NUMERIC(5,2),
  status          TEXT NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','generated','published','failed')),
  failure_reason  TEXT,
  created_at      TIMESTAMP NOT NULL DEFAULT now(),
  generated_at    TIMESTAMP,
  published_at    TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_episodes_status ON episodes (status);
CREATE INDEX IF NOT EXISTS idx_episodes_movie  ON episodes (movie_title_fr);

CREATE TABLE IF NOT EXISTS runs (
  id           SERIAL PRIMARY KEY,
  episode_id   INT REFERENCES episodes(id) ON DELETE CASCADE,
  step         TEXT NOT NULL,
  ok           BOOLEAN NOT NULL,
  details      JSONB,
  created_at   TIMESTAMP NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION next_episode_number() RETURNS INT AS $$
  SELECT COALESCE(MAX(episode_number), 0) + 1 FROM episodes;
$$ LANGUAGE SQL;
