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