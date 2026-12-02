-- Skema story-db. Membutuhkan SQLite 3.37+ (tabel STRICT).
-- PRAGMA foreign_keys berlaku per koneksi dan tidak tersimpan di file .db:
-- jalankan lagi di setiap koneksi baru (termasuk aplikasi Python nanti).
PRAGMA foreign_keys = ON;

-- Hierarki cerita: arc, plot, subplot

CREATE TABLE arc (
  id        INTEGER PRIMARY KEY,
  title     TEXT NOT NULL,
  position  INTEGER NOT NULL UNIQUE
) STRICT;

CREATE TABLE plot (
  id        INTEGER PRIMARY KEY,
  arc_id    INTEGER NOT NULL REFERENCES arc(id),
  title     TEXT NOT NULL,
  position  INTEGER NOT NULL,
  UNIQUE (arc_id, position)
) STRICT;

CREATE TABLE subplot (
  id       INTEGER PRIMARY KEY,
  plot_id  INTEGER NOT NULL REFERENCES plot(id),
  title    TEXT NOT NULL
) STRICT;
CREATE INDEX idx_subplot_plot ON subplot (plot_id);

-- Model Labov: kategori dan segmen

CREATE TABLE labov_category (
  id              INTEGER PRIMARY KEY,
  name            TEXT NOT NULL UNIQUE,
  question        TEXT NOT NULL,
  holds_subplots  INTEGER NOT NULL DEFAULT 0 CHECK (holds_subplots IN (0, 1))
) STRICT;
  -- holds_subplots = 1: kategori ini berisi subplot (Complicating Action).

CREATE TABLE segment (
  id           INTEGER PRIMARY KEY,
  category_id  INTEGER NOT NULL REFERENCES labov_category(id),
  plot_id      INTEGER REFERENCES plot(id),
  subplot_id   INTEGER REFERENCES subplot(id),
  position     INTEGER,
  content      TEXT NOT NULL,
  UNIQUE (subplot_id, position),
  CHECK ((plot_id IS NULL) <> (subplot_id IS NULL)),
  CHECK ((subplot_id IS NULL) = (position IS NULL))
) STRICT;
CREATE INDEX idx_segment_category   ON segment (category_id);

CREATE UNIQUE INDEX one_category_per_plot
ON segment (plot_id, category_id)
WHERE plot_id IS NOT NULL;

CREATE TRIGGER segment_check_insert
BEFORE INSERT ON segment
BEGIN
  SELECT RAISE(ABORT, 'Kategori ini harus berada di subplot')
  WHERE (SELECT holds_subplots FROM labov_category WHERE id = NEW.category_id) = 1
    AND NEW.subplot_id IS NULL;

  SELECT RAISE(ABORT, 'Kategori ini harus berada di plot')
  WHERE (SELECT holds_subplots FROM labov_category WHERE id = NEW.category_id) = 0
    AND NEW.plot_id IS NULL;
END;

CREATE TRIGGER segment_check_update
BEFORE UPDATE OF category_id, plot_id, subplot_id ON segment
BEGIN
  SELECT RAISE(ABORT, 'Complicating Action harus berada di subplot')
  WHERE (SELECT name FROM labov_category WHERE id = NEW.category_id)
          = 'Complicating Action'
    AND NEW.subplot_id IS NULL;

  SELECT RAISE(ABORT, 'Kategori selain Complicating Action harus berada di plot')
  WHERE (SELECT name FROM labov_category WHERE id = NEW.category_id)
          <> 'Complicating Action'
    AND NEW.plot_id IS NULL;
END;

-- Evaluation (anotasi pada segmen)

CREATE TABLE evaluation_device (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE evaluation (
  id          INTEGER PRIMARY KEY,
  segment_id  INTEGER NOT NULL REFERENCES segment(id) ON DELETE CASCADE,
  device_id   INTEGER NOT NULL REFERENCES evaluation_device(id),
  excerpt     TEXT NOT NULL,
  UNIQUE (segment_id, device_id, excerpt)
) STRICT;
CREATE INDEX idx_evaluation_device  ON evaluation (device_id);

CREATE TRIGGER evaluation_excerpt_insert
BEFORE INSERT ON evaluation
BEGIN
  SELECT RAISE(ABORT, 'excerpt tidak ditemukan di content segmen')
  WHERE instr((SELECT content FROM segment WHERE id = NEW.segment_id), NEW.excerpt) = 0;
END;

CREATE TRIGGER evaluation_excerpt_update
BEFORE UPDATE OF segment_id, excerpt ON evaluation
BEGIN
  SELECT RAISE(ABORT, 'excerpt tidak ditemukan di content segmen')
  WHERE instr((SELECT content FROM segment WHERE id = NEW.segment_id), NEW.excerpt) = 0;
END;

-- Soundtrack

CREATE TABLE artist (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE soundtrack (
  id         INTEGER PRIMARY KEY,
  title      TEXT NOT NULL,
  artist_id  INTEGER NOT NULL REFERENCES artist(id),
  UNIQUE (artist_id, title)
) STRICT;

CREATE TABLE segment_soundtrack (
  segment_id     INTEGER NOT NULL REFERENCES segment(id) ON DELETE CASCADE,
  soundtrack_id  INTEGER NOT NULL REFERENCES soundtrack(id),
  association    TEXT NOT NULL DEFAULT 'during'
                 CHECK (association IN ('during', 'later')),
  PRIMARY KEY (segment_id, soundtrack_id)
) STRICT;
CREATE INDEX idx_segment_soundtrack_soundtrack ON segment_soundtrack (soundtrack_id);


-- Karakter dan Gambar

CREATE TABLE character (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  note  TEXT
) STRICT;

CREATE TABLE segment_character (
  segment_id    INTEGER NOT NULL REFERENCES segment(id) ON DELETE CASCADE,
  character_id  INTEGER NOT NULL REFERENCES character(id),
  PRIMARY KEY (segment_id, character_id)
) STRICT;
CREATE INDEX idx_segment_character_character ON segment_character (character_id);

CREATE TABLE image (
  id          INTEGER PRIMARY KEY,
  segment_id  INTEGER NOT NULL REFERENCES segment(id) ON DELETE CASCADE,
  file_path   TEXT NOT NULL UNIQUE
              CHECK (file_path LIKE 'media/%' AND file_path NOT LIKE '%..%'),
  caption     TEXT
) STRICT;
CREATE INDEX idx_image_segment ON image (segment_id);

-- View

CREATE VIEW v_segment_full AS
SELECT segment.id        AS segment_id,
       arc.title         AS arc,
       arc.position      AS arc_pos,
       plot.title        AS plot,
       plot.position     AS plot_pos,
       subplot.title     AS subplot,
       labov_category.name AS category,
       segment.position  AS position,
       segment.content   AS content
FROM segment
JOIN labov_category ON labov_category.id = segment.category_id
LEFT JOIN subplot   ON subplot.id        = segment.subplot_id
JOIN plot           ON plot.id           = COALESCE(segment.plot_id, subplot.plot_id)
JOIN arc            ON arc.id            = plot.arc_id
;
