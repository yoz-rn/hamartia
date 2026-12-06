DROP TRIGGER segment_check_insert;
DROP TRIGGER segment_check_update;

CREATE TRIGGER segment_check_insert
BEFORE INSERT ON segment
BEGIN
  SELECT RAISE(ABORT, 'This category must be in a subplot')
  WHERE (SELECT holds_subplots FROM labov_category WHERE id = NEW.category_id) = 1
    AND NEW.subplot_id IS NULL;

  SELECT RAISE(ABORT, 'This category must be in a plot')
  WHERE (SELECT holds_subplots FROM labov_category WHERE id = NEW.category_id) = 0
    AND NEW.plot_id IS NULL;
END;

CREATE TRIGGER segment_check_update
BEFORE UPDATE OF category_id, plot_id, subplot_id ON segment
BEGIN
  SELECT RAISE(ABORT, 'This category must be in a subplot')
  WHERE (SELECT holds_subplots FROM labov_category WHERE id = NEW.category_id) = 1
    AND NEW.subplot_id IS NULL;

  SELECT RAISE(ABORT, 'This category must be in a plot')
  WHERE (SELECT holds_subplots FROM labov_category WHERE id = NEW.category_id) = 0
    AND NEW.plot_id IS NULL;
END;

CREATE INDEX idx_segment_category   ON segment (category_id);
CREATE INDEX idx_evaluation_device  ON evaluation (device_id);