INSERT INTO labov_category (name, question, holds_subplots) VALUES
  ('Abstract',            'What was this about?',         0),
  ('Orientation',         'Who or what, when and where?', 0),
  ('Complicating Action', 'Then what happened?',          1),
  ('Resolution',          'What finally happened?',       0),
  ('Coda',                'How does it all end?',         0);

INSERT INTO evaluation_device (name) VALUES
  ('Intensifier'), ('Negative'), ('Modal verb'), ('Repetition'),
  ('Evaluative commentary'), ('Embedded speech'),
  ('Comparison with unrealised event');