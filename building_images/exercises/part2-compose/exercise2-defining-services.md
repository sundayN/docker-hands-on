# Exercise 2: Defining Services in Docker Compose

## Introduction

A service in Docker Compose represents a container that will run as part of your application. This exercise explores the various options for configuring services in Docker Compose files, allowing you to create more complex and flexible multi-container applications.

## Objectives

- Define and configure multiple services in Docker Compose
- Understand service configuration options
- Use different image sources (build vs. pull)
- Configure environment variables and ports
- Implement service dependencies

## Prerequisites

- Completed Exercise 1: Introduction to Docker Compose
- Docker and Docker Compose installed on your system

## Instructions

### Step 1: Service Definition Basics

Let's create a new Docker Compose file with multiple services:

1. Create a new project directory:
   ```bash
   mkdir -p ~/services-demo
   cd ~/services-demo
   ```

2. Create a docker-compose.yml file:
   ```bash
   cat > docker-compose.yml << 'EOF'
   version: '3'
   services:
     # Web frontend service
     frontend:
       image: nginx:alpine
       ports:
         - "8080:80"
       volumes:
         - ./frontend:/usr/share/nginx/html
     
     # API service
     api:
       build: ./api
       ports:
         - "3000:3000"
       environment:
         - DB_HOST=database
         - DB_USER=postgres
         - DB_PASS=example
         - DB_NAME=mydatabase
       depends_on:
         - database
     
     # Database service
     database:
       image: postgres:13
       volumes:
         - db-data:/var/lib/postgresql/data
       environment:
         - POSTGRES_PASSWORD=example
         - POSTGRES_DB=mydatabase

   # Volume definitions
   volumes:
     db-data:
   EOF
   ```

3. Create the required directories:
   ```bash
   mkdir -p frontend api
   ```

4. Create a simple frontend:
   ```bash
   cat > frontend/index.html << 'EOF'
   <!DOCTYPE html>
   <html>
   <head>
     <title>Multi-Service Application</title>
     <style>
       body { font-family: Arial, sans-serif; margin: 40px; }
       .container { max-width: 800px; margin: 0 auto; }
       .card { background: #f4f4f4; padding: 20px; border-radius: 5px; margin-bottom: 20px; }
     </style>
   </head>
   <body>
     <div class="container">
       <h1>Multi-Service Application</h1>
       <div class="card">
         <h2>Frontend Service</h2>
         <p>This is served by the Nginx container.</p>
       </div>
       <div class="card">
         <h2>API Status</h2>
         <div id="api-status">Checking API connection...</div>
       </div>
       <div class="card">
         <h2>Database Status</h2>
         <div id="db-status">Checking database connection...</div>
       </div>
     </div>

     <script>
       // Simple function to check API status
       fetch('http://localhost:3000/status')
         .then(response => response.json())
         .then(data => {
           document.getElementById('api-status').innerText = `API is ${data.status}`;
           document.getElementById('db-status').innerText = `Database is ${data.dbStatus}`;
         })
         .catch(err => {
           document.getElementById('api-status').innerText = `API connection failed: ${err}`;
         });
     </script>
   </body>
   </html>
   EOF
   ```

5. Create an API service:
   ```bash
   cat > api/package.json << 'EOF'
   {
     "name": "api-service",
     "version": "1.0.0",
     "description": "API service for Docker Compose demo",
     "main": "server.js",
     "dependencies": {
       "express": "^4.17.1",
       "pg": "^8.7.1",
       "cors": "^2.8.5"
     }
   }
   EOF
   ```

   ```bash
   cat > api/server.js << 'EOF'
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
   EOF
   ```

6. Create a Dockerfile for the API:
   ```bash
   cat > api/Dockerfile << 'EOF'
   FROM node:14-alpine

   WORKDIR /app

   COPY package*.json ./
   RUN npm install

   COPY server.js ./

   EXPOSE 3000

   CMD ["node", "server.js"]
   EOF
   ```

### Step 2: Understanding Service Configuration Options

Let's review the key configuration options used in our docker-compose.yml:

1. **Image Sources**:
   - `image: nginx:alpine`: Pulls an image from a registry
   - `build: ./api`: Builds an image from a local Dockerfile

2. **Ports**:
   - `ports: - "8080:80"`: Maps host port 8080 to container port 80

3. **Volumes**:
   - `./frontend:/usr/share/nginx/html`: Mounts a host directory into the container
   - `db-data:/var/lib/postgresql/data`: Uses a named volume

4. **Environment Variables**:
   - `environment: - DB_HOST=database`: Sets environment variables

5. **Dependencies**:
   - `depends_on: - database`: Ensures the database container starts first

### Step 3: Starting the Multi-Service Application

Start the application:

```bash
docker-compose up -d
```

This will:
1. Create a network for your application
2. Build the API image
3. Pull the nginx:alpine and postgres:13 images if needed
4. Start all three services

### Step 4: Inspecting the Application

1. Check the status of all services:
   ```bash
   docker-compose ps
   ```

2. View the logs:
   ```bash
   docker-compose logs
   ```

3. Access the application:
   - Open http://localhost:8080 in your browser
   - This should show the frontend with API and database status

### Step 5: Advanced Service Configuration

Let's update our docker-compose.yml to include more configuration options:

```bash
cat > docker-compose.extended.yml << 'EOF'
version: '3'
services:
  frontend:
    image: nginx:alpine
    ports:
      - "8080:80"
    volumes:
      - ./frontend:/usr/share/nginx/html
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:80"]
      interval: 30s
      timeout: 10s
      retries: 3
  
  api:
    build: 
      context: ./api
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - DB_HOST=database
      - DB_USER=postgres
      - DB_PASS=example
      - DB_NAME=mydatabase
    depends_on:
      - database
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/status"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          cpus: '0.50'
          memory: 256M
  
  database:
    image: postgres:13
    volumes:
      - db-data:/var/lib/postgresql/data
    environment:
      - POSTGRES_PASSWORD=example
      - POSTGRES_DB=mydatabase
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  db-data:
EOF
```

Key additions:
- `restart: unless-stopped`: Container restart policy
- `healthcheck`: Container health checks
- `deploy: resources: limits`: Resource constraints
- `build: context: ./api`: Explicit build context

### Step 6: Service Networks

You can explicitly configure networks for your services:

```bash
cat > docker-compose.networks.yml << 'EOF'
version: '3'
services:
  frontend:
    image: nginx:alpine
    ports:
      - "8080:80"
    volumes:
      - ./frontend:/usr/share/nginx/html
    networks:
      - frontend-network
      - api-network

  api:
    build: ./api
    ports:
      - "3000:3000"
    environment:
      - DB_HOST=database
      - DB_USER=postgres
      - DB_PASS=example
      - DB_NAME=mydatabase
    networks:
      - api-network
      - db-network
    depends_on:
      - database

  database:
    image: postgres:13
    volumes:
      - db-data:/var/lib/postgresql/data
    environment:
      - POSTGRES_PASSWORD=example
      - POSTGRES_DB=mydatabase
    networks:
      - db-network

networks:
  frontend-network:
  api-network:
  db-network:

volumes:
  db-data:
EOF
```

This creates isolated network segments, enhancing security by ensuring services only connect to what they need.

### Step 7: Using Environment Files

Instead of specifying environment variables directly, you can use environment files:

1. Create an env file for the API:
   ```bash
   cat > api.env << 'EOF'
   DB_HOST=database
   DB_USER=postgres
   DB_PASS=example
   DB_NAME=mydatabase
   EOF
   ```

2. Create an env file for the database:
   ```bash
   cat > db.env << 'EOF'
   POSTGRES_PASSWORD=example
   POSTGRES_DB=mydatabase
   EOF
   ```

3. Update your compose file:
   ```bash
   cat > docker-compose.env-files.yml << 'EOF'
   version: '3'
   services:
     frontend:
       image: nginx:alpine
       ports:
         - "8080:80"
       volumes:
         - ./frontend:/usr/share/nginx/html
     
     api:
       build: ./api
       ports:
         - "3000:3000"
       env_file:
         - api.env
       depends_on:
         - database
     
     database:
       image: postgres:13
       volumes:
         - db-data:/var/lib/postgresql/data
       env_file:
         - db.env

   volumes:
     db-data:
   EOF
   ```

### Step 8: Cleaning Up

When you're done, stop and remove the containers:

```bash
docker-compose down -v
```

## Discussion

Consider these points:
- What are the advantages of using named volumes versus bind mounts?
- How does the `depends_on` option affect the startup order, and what are its limitations?
- Why might you want to define separate networks for your services?
- What's the difference between `restart: always` and `restart: unless-stopped`?

## Next Steps

In the next exercise, you'll learn about networks and dependencies in Docker Compose.
