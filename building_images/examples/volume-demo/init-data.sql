CREATE TABLE test (id serial PRIMARY KEY, name VARCHAR(50), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

INSERT INTO test (name) VALUES 
  ('Persistent Data 1'),
  ('Persistent Data 2'),
  ('Persistent Data 3');

