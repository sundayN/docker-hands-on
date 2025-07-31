# Exercise 3: Networks and Dependencies in Docker Compose

## Introduction

Proper network configuration and service dependencies are crucial for creating robust multi-container applications. This exercise explores Docker Compose networking concepts, service dependencies, and how containers communicate with each other.

## Objectives

- Understand Docker Compose networking
- Configure custom networks with specific drivers
- Create proper service dependencies
- Troubleshoot network connectivity issues
- Implement advanced network configurations

## Prerequisites

- Completed Exercise 2: Defining Services in Docker Compose
- Docker and Docker Compose installed on your system

## Instructions

### Step 1: Understanding Docker Compose Networking

By default, Docker Compose sets up a single network for your app. Each container joins this network and can reach other containers at hostnames identical to the service names.

Let's create a basic setup to visualize networking:

1. Create a project directory:
   ```bash
   mkdir -p ~/network-demo
   cd ~/network-demo
   ```

2. Create a basic compose file:
   ```bash
   cat > docker-compose.yml << 'EOF'
   version: '3'
   services:
     service1:
       image: alpine
       command: sh -c "ping -c 5 service2 && ping -c 5 service3"
       depends_on:
         - service2
         - service3
     
     service2:
       image: alpine
       command: sleep 60
     
     service3:
       image: alpine
       command: sleep 60
   EOF
   ```

3. Run the services:
   ```bash
   docker-compose up
   ```

Notice how `service1` can ping the other services using their service names as hostnames. This automatic DNS resolution is a key feature of Docker's networking.

### Step 2: Creating Custom Networks

Let's create a more complex network setup:

1. Create a new compose file with custom networks:
   ```bash
   cat > docker-compose.networks.yml << 'EOF'
   version: '3'
   services:
     frontend:
       image: nginx:alpine
       networks:
         - frontend-network
     
     backend:
       image: alpine
       command: sh -c "while true; do sleep 1; done"
       networks:
         - frontend-network
         - backend-network
     
     database:
       image: alpine
       command: sh -c "while true; do sleep 1; done"
       networks:
         - backend-network
   
   networks:
     frontend-network:
       driver: bridge
     
     backend-network:
       driver: bridge
   EOF
   ```

2. Run the services:
   ```bash
   docker-compose -f docker-compose.networks.yml up -d
   ```

3. Test connectivity between services:
   ```bash
   # Frontend can reach backend
   docker-compose -f docker-compose.networks.yml exec frontend ping -c 2 backend
   
   # Backend can reach database
   docker-compose -f docker-compose.networks.yml exec backend ping -c 2 database
   
   # Frontend cannot reach database
   docker-compose -f docker-compose.networks.yml exec frontend ping -c 2 database
   ```

The last command should fail because `frontend` and `database` are on separate networks, with no direct connection between them.

### Step 3: Network Drivers

Docker supports multiple network drivers. Let's explore them:

1. Create a compose file with different network types:
   ```bash
   cat > docker-compose.drivers.yml << 'EOF'
   version: '3'
   services:
     service1:
       image: alpine
       command: sh -c "while true; do sleep 1; done"
       networks:
         - bridge-net
         - host-net
         - none-net
   
   networks:
     bridge-net:
       driver: bridge
     
     host-net:
       driver: host
     
     none-net:
       driver: none
   EOF
   ```

2. Common network drivers:
   - `bridge`: Default isolated network on the host
   - `host`: Uses the host's networking directly (no isolation)
   - `none`: No networking
   - `overlay`: For swarm services across multiple Docker hosts

### Step 4: Understanding Service Dependencies

Docker Compose dependencies control startup order but don't wait for services to be "ready." Let's explore this:

1. Create a compose file demonstrating dependencies:
   ```bash
   cat > docker-compose.depends.yml << 'EOF'
   version: '3'
   services:
     web:
       image: alpine
       command: sh -c "echo 'Web service waiting for API...' && sleep 5 && wget -O- api:8000 || echo 'API service not ready'"
       depends_on:
         - api
     
     api:
       image: python:3.9-alpine
       command: sh -c "echo 'API starting (takes 10 seconds)...' && sleep 10 && python -m http.server 8000"
   EOF
   ```

2. Run the services:
   ```bash
   docker-compose -f docker-compose.depends.yml up
   ```

Notice that `web` starts after `api`, but `api` isn't ready when `web` tries to connect. `depends_on` only guarantees startup order, not readiness.

### Step 5: Implementing Health Checks and Condition

For services that need to wait for others to be fully ready, we can use health checks and conditions:

1. Create a compose file with health checks:
   ```bash
   cat > docker-compose.healthcheck.yml << 'EOF'
   version: '3'
   services:
     web:
       image: alpine
       command: sh -c "echo 'Web service waiting for API...' && sleep 5 && wget -O- api:8000"
       depends_on:
         api:
           condition: service_healthy
     
     api:
       image: python:3.9-alpine
       command: sh -c "echo 'API starting (takes 10 seconds)...' && sleep 10 && python -m http.server 8000"
       healthcheck:
         test: ["CMD", "wget", "-O-", "http://localhost:8000"]
         interval: 2s
         timeout: 5s
         retries: 5
         start_period: 5s
   EOF
   ```

2. Run the services:
   ```bash
   docker-compose -f docker-compose.healthcheck.yml up
   ```

Now `web` will wait until `api` is truly ready before attempting to connect.

### Step 6: Practical Network Application

Let's create a more practical example with a web application, API, and database:

1. Create a new directory for this application:
   ```bash
   mkdir -p ~/network-app-demo
   cd ~/network-app-demo
   ```

2. Create directories for each service:
   ```bash
   mkdir -p web api db
   ```

3. Set up a simple Flask API:
   ```bash
   cat > api/app.py << 'EOF'
   import os
   import time
   from flask import Flask, jsonify
   import psycopg2
   from flask_cors import CORS

   app = Flask(__name__)
   CORS(app)

   def get_db_connection():
       # Wait for DB to be ready
       max_retries = 30
       retries = 0
       while retries < max_retries:
           try:
               conn = psycopg2.connect(
                   host=os.environ.get('DB_HOST', 'db'),
                   database=os.environ.get('DB_NAME', 'postgres'),
                   user=os.environ.get('DB_USER', 'postgres'),
                   password=os.environ.get('DB_PASSWORD', 'postgres')
               )
               return conn
           except psycopg2.OperationalError:
               retries += 1
               print(f"Database connection failed. Retrying ({retries}/{max_retries})...")
               time.sleep(1)
       
       raise Exception("Could not connect to database after multiple retries")

   @app.route('/api/status')
   def status():
       return jsonify({"status": "API is running"})

   @app.route('/api/db-test')
   def db_test():
       try:
           conn = get_db_connection()
           cur = conn.cursor()
           cur.execute('SELECT version();')
           db_version = cur.fetchone()[0]
           cur.close()
           conn.close()
           return jsonify({"status": "success", "db_version": db_version})
       except Exception as e:
           return jsonify({"status": "error", "message": str(e)}), 500

   if __name__ == '__main__':
       app.run(host='0.0.0.0', port=5000)
   EOF
   ```

4. Create a requirements.txt file for the API:
   ```bash
   cat > api/requirements.txt << 'EOF'
   Flask==2.0.1
   psycopg2-binary==2.9.1
   flask-cors==3.0.10
   EOF
   ```

5. Create a Dockerfile for the API:
   ```bash
   cat > api/Dockerfile << 'EOF'
   FROM python:3.9-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY app.py .

   HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
     CMD curl -f http://localhost:5000/api/status || exit 1

   CMD ["python", "app.py"]
   EOF
   ```

6. Create a simple web frontend:
   ```bash
   cat > web/index.html << 'EOF'
   <!DOCTYPE html>
   <html>
   <head>
     <title>Docker Compose Networking Demo</title>
     <style>
       body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
       .container { max-width: 800px; margin: 0 auto; }
       .card { background: #f5f5f5; padding: 20px; border-radius: 5px; margin-bottom: 20px; }
       button { padding: 10px 15px; background: #4CAF50; color: white; border: none; cursor: pointer; }
       pre { background: #eee; padding: 10px; overflow: auto; }
     </style>
   </head>
   <body>
     <div class="container">
       <h1>Docker Compose Networking Demo</h1>
       
       <div class="card">
         <h2>API Status</h2>
         <button onclick="checkApiStatus()">Check API Status</button>
         <div id="api-status">Click the button to check API status</div>
       </div>
       
       <div class="card">
         <h2>Database Connection</h2>
         <button onclick="checkDbConnection()">Test Database Connection</button>
         <div id="db-status">Click the button to test database connection</div>
       </div>
     </div>

     <script>
       function checkApiStatus() {
         fetch('http://localhost:5000/api/status')
           .then(response => response.json())
           .then(data => {
             document.getElementById('api-status').innerHTML = 
               `<pre>${JSON.stringify(data, null, 2)}</pre>`;
           })
           .catch(error => {
             document.getElementById('api-status').innerHTML = 
               `<pre>Error: ${error}</pre>`;
           });
       }
       
       function checkDbConnection() {
         fetch('http://localhost:5000/api/db-test')
           .then(response => response.json())
           .then(data => {
             document.getElementById('db-status').innerHTML = 
               `<pre>${JSON.stringify(data, null, 2)}</pre>`;
           })
           .catch(error => {
             document.getElementById('db-status').innerHTML = 
               `<pre>Error: ${error}</pre>`;
           });
       }
     </script>
   </body>
   </html>
   EOF
   ```

7. Create a Dockerfile for the web frontend:
   ```bash
   cat > web/Dockerfile << 'EOF'
   FROM nginx:alpine

   COPY index.html /usr/share/nginx/html/

   HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
     CMD wget -O- http://localhost:80 >/dev/null || exit 1
   EOF
   ```

8. Create a Docker Compose file with proper network configuration:
   ```bash
   cat > docker-compose.yml << 'EOF'
   version: '3'
   services:
     web:
       build: ./web
       ports:
         - "8080:80"
       networks:
         - frontend
       depends_on:
         - api
     
     api:
       build: ./api
       environment:
         - DB_HOST=db
         - DB_USER=postgres
         - DB_PASSWORD=postgres
         - DB_NAME=postgres
       networks:
         - frontend
         - backend
       ports:
         - "5000:5000"
       depends_on:
         db:
           condition: service_healthy
     
     db:
       image: postgres:13-alpine
       environment:
         - POSTGRES_PASSWORD=postgres
       networks:
         - backend
       volumes:
         - db-data:/var/lib/postgresql/data
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U postgres"]
         interval: 5s
         timeout: 5s
         retries: 5

   networks:
     frontend:
       driver: bridge
     backend:
       driver: bridge

   volumes:
     db-data:
   EOF
   ```

9. Start the application:
   ```bash
   docker-compose up -d
   ```

10. Access the application at http://localhost:8080

Notice how the network is segmented:
- The web frontend can only access the API, not the database directly
- The API can access both the web frontend and the database
- The database is isolated on the backend network

### Step 7: Network Troubleshooting

If you encounter network issues, here are some troubleshooting techniques:

1. Inspect networks:
   ```bash
   docker network ls
   docker network inspect network-app-demo_frontend
   ```

2. Check container networking from inside:
   ```bash
   # Check DNS resolution
   docker-compose exec api nslookup db
   
   # Check connectivity
   docker-compose exec api ping db
   
   # Check if port is open
   docker-compose exec api nc -zv db 5432
   ```

3. View network connection details:
   ```bash
   docker-compose exec api netstat -tuln
   ```

### Step 8: Cleaning Up

Clean up all resources:

```bash
docker-compose down -v
cd ~/network-demo
docker-compose down
docker-compose -f docker-compose.networks.yml down
docker-compose -f docker-compose.drivers.yml down
docker-compose -f docker-compose.depends.yml down
docker-compose -f docker-compose.healthcheck.yml down
```

## Discussion

Consider these points:
- How does Docker's automatic DNS resolution simplify container communication?
- What are the security benefits of using multiple isolated networks?
- When would you use the host network driver instead of the default bridge?
- What strategies can you use to ensure services only start when their dependencies are truly ready?

## Next Steps

In the next exercise, you'll learn about managing data with volumes and persistence in Docker Compose.
