const express = require('express');
const { Pool } = require('pg');

const app = express();
const port = 3000;

// Database connection
const pool = new Pool({
  host: process.env.DB_HOST,
  user: process.env.DB_USER || 'postgres',
  password: process.env.DB_PASS,
  database: process.env.DB_NAME || 'demo'
});

// Routes
app.get('/', async (req, res) => {
  res.send(`
    <h1>Volume Demo App</h1>
    <p>A simple app demonstrating Docker volumes</p>
    <a href="/data">View Data</a>
  `);
});

app.get('/data', async (req, res) => {
  try {
    const result = await pool.query('SELECT * FROM demo_table');
    let tableHtml = '<h2>Data from PostgreSQL:</h2>';
    tableHtml += '<table border="1"><tr><th>ID</th><th>Message</th><th>Created At</th></tr>';
    
    result.rows.forEach(row => {
      tableHtml += `<tr><td>${row.id}</td><td>${row.message}</td><td>${row.created_at}</td></tr>`;
    });
    
    tableHtml += '</table>';
    res.send(`
      <h1>Volume Demo App - Data</h1>
      ${tableHtml}
      <p><a href="/">Back to Home</a></p>
    `);
  } catch (err) {
    res.status(500).send(`Database error: ${err.message}`);
  }
});

// Start server
app.listen(port, () => {
  console.log(`App listening at http://localhost:${port}`);
});
