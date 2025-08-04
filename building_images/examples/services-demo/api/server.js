const express = require('express');
const { Pool } = require('pg');
const cors = require('cors');

const app = express();
const port = process.env.PORT || 3000;

// Enable CORS for frontend
app.use(cors());

// Database configuration
const pool = new Pool({
  host: process.env.DB_HOST,
  user: process.env.DB_USER,
  password: process.env.DB_PASS,
  database: process.env.DB_NAME
});

// Create a test table if it doesn't exist
const initializeDb = async () => {
  try {
    await pool.query(`
      CREATE TABLE IF NOT EXISTS api_status (
        id SERIAL PRIMARY KEY,
        status TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      )
    `);
    
    // Insert a status record
    await pool.query(`
      INSERT INTO api_status (status) VALUES ('operational')
    `);
    
    console.log('Database initialized successfully');
  } catch (err) {
    console.error('Database initialization error', err);
  }
};

// Initialize after a delay to allow database to be ready
setTimeout(initializeDb, 10000);

// API endpoints
app.get('/status', async (req, res) => {
  try {
    const dbResult = await pool.query('SELECT NOW()');
    res.json({
      status: 'running',
      dbStatus: dbResult.rows[0] ? 'connected' : 'error',
      timestamp: new Date()
    });
  } catch (err) {
    res.json({
      status: 'running',
      dbStatus: `error: ${err.message}`,
      timestamp: new Date()
    });
  }
});

app.listen(port, () => {
  console.log(`API service running on port ${port}`);
});
