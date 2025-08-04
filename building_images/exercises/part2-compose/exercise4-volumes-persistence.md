# Exercise 4: Volumes and Persistence in Docker Compose

## Introduction

Data persistence is a crucial aspect of running containers in production. By default, data inside a container is ephemeral - it disappears when the container is removed. Docker volumes solve this problem by providing a way to persist data outside the container lifecycle. This exercise explores different approaches to data persistence in Docker Compose.

## Objectives

- Understand different types of data persistence in Docker
- Configure named volumes in Docker Compose
- Use bind mounts for development workflows
- Implement volume drivers for specialized storage needs
- Manage data between container restarts

## Prerequisites

- Completed Exercise 3: Networks and Dependencies
- Docker and Docker Compose installed on your system

## Instructions

### Step 1: Understanding Docker Storage Options

Docker offers several options for persisting data:

1. **Volumes**: Managed by Docker, stored in a part of the host filesystem that's controlled by Docker
2. **Bind Mounts**: Map a host file or directory to a container file or directory
3. **tmpfs mounts**: Store data in the host system's memory

Let's explore each option using Docker Compose.

### Step 2: Using Named Volumes

Named volumes are the preferred way to persist data in Docker:

1. Create a project directory:
   ```bash
   mkdir -p ~/volume-demo
   cd ~/volume-demo
   ```

2. Create a Docker Compose file with a named volume:
   ```bash
   cat > docker-compose.volume.yml << 'EOF'
   version: '3'
   services:
     db:
       image: postgres:13-alpine
       environment:
         - POSTGRES_PASSWORD=example
       volumes:
         - postgres-data:/var/lib/postgresql/data
   
   volumes:
     postgres-data:
   EOF
   ```

3. Start the container:
   ```bash
   docker compose -f docker-compose.volume.yml up -d
   ```

4. Create a test table and insert data:
   ```bash
   docker compose -f docker-compose.volume.yml exec db psql -U postgres -c "CREATE TABLE test (id serial PRIMARY KEY, name VARCHAR(50));"
   docker compose -f docker-compose.volume.yml exec db psql -U postgres -c "INSERT INTO test (name) VALUES ('Persistent Data');"
   docker compose -f docker-compose.volume.yml exec db psql -U postgres -c "SELECT * FROM test;"
   ```

5. Stop and remove the container:
   ```bash
   docker compose -f docker-compose.volume.yml down
   ```

6. Start the container again:
   ```bash
   docker compose -f docker-compose.volume.yml up -d
   ```

7. Verify the data is still there:
   ```bash
   docker compose -f docker-compose.volume.yml exec db psql -U postgres -c "SELECT * FROM test;"
   ```

The data persists because it's stored in a named volume that exists independently of the container lifecycle.

### Step 3: Inspecting Volumes

Let's examine the volume we created:

```bash
# List all volumes
docker volume ls

# Get details about a specific volume
docker volume inspect volume-demo_postgres-data
```

You'll see the volume's mount point on the host, which is where Docker stores the data.

### Step 4: Using Bind Mounts

Bind mounts are useful for development workflows, allowing you to edit files on the host and see changes immediately in the container:

1. Create a simple web application:
   ```bash
   mkdir -p web-app
   cat > web-app/index.html << 'EOF'
   <!DOCTYPE html>
   <html>
   <head>
     <title>Bind Mount Demo</title>
   </head>
   <body>
     <h1>Hello from a bind-mounted file!</h1>
     <p>Edit this file on your host to see changes immediately.</p>
   </body>
   </html>
   EOF
   ```

2. Create a Docker Compose file with a bind mount:
   ```bash
   cat > docker-compose.bind.yml << 'EOF'
   version: '3'
   services:
     web:
       image: nginx:alpine
       ports:
         - "8080:80"
       volumes:
         - ./web-app:/usr/share/nginx/html
   EOF
   ```

3. Start the container:
   ```bash
   docker compose -f docker-compose.bind.yml up -d
   ```

4. Access the web application:
   ```bash
   curl http://localhost:8080
   ```

5. Modify the file on your host:
   ```bash
   echo "<h2>This change is immediately visible!</h2>" >> web-app/index.html
   ```

6. Access the application again to see the change:
   ```bash
   curl http://localhost:8080
   ```

The change is immediately visible without rebuilding or restarting the container.

### Step 5: Volume Types in a Multi-Container Application

Let's create a more realistic example with different volume types:

1. Create a Docker Compose file for a web application with database:
   ```bash
   cat > docker-compose.multi.yml << 'EOF'
   version: '3'
   services:
     web:
       image: node:14-alpine
       command: sh -c "cd /app && npm install && npm start"
       ports:
         - "3000:3000"
       volumes:
         # Bind mount for development
         - ./app:/app
       depends_on:
         - db
       environment:
         - DB_HOST=db
         - DB_USER=postgres
         - DB_PASS=example
         - DB_NAME=demo
     
     db:
       image: postgres:13-alpine
       environment:
         - POSTGRES_PASSWORD=example
         - POSTGRES_DB=demo
       volumes:
         # Named volume for database data
         - postgres-data:/var/lib/postgresql/data
         # Bind mount for initialization scripts
         - ./init-scripts:/docker-entrypoint-initdb.d
   
   volumes:
     postgres-data:
   EOF
   ```

2. Create the application directory and files:
   ```bash
   mkdir -p app init-scripts
   ```

3. Create a package.json file:
   ```bash
   cat > app/package.json << 'EOF'
   {
     "name": "volume-demo-app",
     "version": "1.0.0",
     "description": "Demo app for Docker Compose volumes",
     "main": "server.js",
     "scripts": {
       "start": "node server.js"
     },
     "dependencies": {
       "express": "^4.17.1",
       "pg": "^8.7.1"
     }
   }
   EOF
   ```

4. Create a simple Node.js application:
   ```bash
   cat > app/server.js << 'EOF'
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
   EOF
   ```

5. Create a database initialization script:
   ```bash
   cat > init-scripts/01-init.sql << 'EOF'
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
   EOF
   ```

6. Start the application:
   ```bash
   docker compose -f docker-compose.multi.yml up -d
   ```

7. Access the application:
   ```bash
   curl http://localhost:3000/data
   ```

This example demonstrates:
- A named volume for database data persistence
- A bind mount for the application code (development workflow)
- A bind mount for database initialization scripts

### Step 6: Volume Access Control

In production environments, you often need to control file ownership and permissions:

1. Create a Docker Compose file with user-specific volume settings:
   ```bash
   cat > docker-compose.permissions.yml << 'EOF'
   version: '3'
   services:
     app:
       image: node:14-alpine
       user: "1000:1000"  # Specify user:group IDs
       volumes:
         - ./data:/app/data
       command: sh -c "id && ls -la /app/data && echo 'Hello, world!' > /app/data/output.txt && ls -la /app/data"
   EOF
   ```

2. Create the data directory:
   ```bash
   mkdir -p data
   ```

3. Run the container:
   ```bash
   docker compose -f docker-compose.permissions.yml up
   ```

4. Check the ownership of the created file:
   ```bash
   ls -la data/
   ```

### Step 7: Volume Drivers

Docker supports volume drivers for specialized storage needs. Let's demonstrate the local driver with options:

```bash
cat > docker-compose.drivers.yml << 'EOF'
version: '3'
services:
  app:
    image: alpine
    volumes:
      - data-volume:/data
    command: sh -c "echo 'Testing volume driver' > /data/test.txt && cat /data/test.txt"

volumes:
  data-volume:
    driver: local
    driver_opts:
      type: 'none'
      o: 'bind'
      device: '${PWD}/local-driver-data'
EOF
```

Create the local directory and run the container:

```bash
mkdir -p local-driver-data
docker compose -f docker-compose.drivers.yml up
```

### Step 8: Volume Backup and Restore

Volumes can be backed up and restored:

1. Create a backup:
   ```bash
   # Identify the volume to back up
   docker volume ls
   
   # Create a backup container
   docker run --rm -v volume-demo_postgres-data:/data -v $(pwd):/backup alpine tar -czvf /backup/postgres-backup.tar.gz /data
   ```

2. Restore from backup:
   ```bash
   # Create a new volume
   docker volume create restored-postgres
   
   # Restore from backup
   docker run --rm -v restored-postgres:/data -v $(pwd):/backup alpine sh -c "cd /data && tar -xzvf /backup/postgres-backup.tar.gz --strip 1"
   ```

### Step 9: Cleaning Up

Clean up all resources:

```bash
docker compose -f docker-compose.volume.yml down -v
docker compose -f docker-compose.bind.yml down
docker compose -f docker-compose.multi.yml down -v
docker compose -f docker-compose.permissions.yml down
docker compose -f docker-compose.drivers.yml down -v

# Remove backup volume if needed
docker volume rm restored-postgres
```

## Discussion

Consider these points:
- When would you use a named volume versus a bind mount?
- What are the security implications of different volume types?
- How do volume permissions affect your containerized applications?
- What strategies can you employ for backing up volume data in a production environment?

## Next Steps

In the next exercise, you'll learn about configuring Docker Compose for different environments.
