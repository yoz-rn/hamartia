CHECK (file_path LIKE 'media/%' AND file_path NOT LIKE '%..%')

DROP TABLE image;

CREATE TABLE image (
  id          INTEGER PRIMARY KEY,
  segment_id  INTEGER NOT NULL REFERENCES segment(id) ON DELETE CASCADE,
  file_path   TEXT NOT NULL UNIQUE
              CHECK (file_path LIKE 'media/%' AND file_path NOT LIKE '%..%'),
  caption     TEXT
) STRICT;

CREATE INDEX idx_image_segment ON image (segment_id);