const express = require('express');
const app = express();
const port = process.env.PORT || 3000;

// Environment-specific behavior
const isDev = process.env.NODE_ENV !== 'production';

// Add some middleware only in development
if (isDev) {
  console.log('Running in DEVELOPMENT mode');
  // This would be where you add development-specific middleware
  app.use((req, res, next) => {
    console.log(`[DEV] ${req.method} ${req.url}`);
    next();
  });
} else {
  console.log('Running in PRODUCTION mode');
}

// Routes
app.get('/', (req, res) => {
  res.send(`
    <h1>Environment: ${process.env.NODE_ENV || 'development'}</h1>
    <p>This app demonstrates different configurations for different environments.</p>
    <ul>
      <li>Environment: ${process.env.NODE_ENV || 'development'}</li>
      <li>Port: ${port}</li>
      <li>Debug Mode: ${isDev ? 'Enabled' : 'Disabled'}</li>
      <li>Database: ${process.env.DB_HOST || 'localhost'}</li>
    </ul>
  `);
});

// Error handling - different in dev vs prod
app.use((err, req, res, next) => {
  console.error(err);
  if (isDev) {
    // In development, show detailed errors
    res.status(500).send(`<h1>Error</h1><pre>${err.stack}</pre>`);
  } else {
    // In production, show generic error
    res.status(500).send('<h1>Something went wrong</h1><p>Please try again later.</p>');
  }
});

app.listen(port, () => {
  console.log(`App listening at http://localhost:${port}`);
});
