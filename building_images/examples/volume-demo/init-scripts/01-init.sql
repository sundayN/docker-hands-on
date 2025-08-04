-- Create demo table
CREATE TABLE demo_table (
  id SERIAL PRIMARY KEY,
  message VARCHAR(100) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert some initial data
INSERT INTO demo_table (message) VALUES 
  ('First message - stored in a volume'),
  ('Second message - persists across restarts'),
  ('Third message - safe from container removal');
