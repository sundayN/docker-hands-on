# Exercise 5: Development vs Production Environments

## Introduction

One of the greatest benefits of Docker is the ability to maintain consistent environments from development to production. However, the requirements for these environments can differ significantly. Development environments prioritize ease of debugging and rapid iteration, while production environments focus on security, performance, and reliability. This exercise explores techniques to manage these differences using Docker Compose.

## Objectives

- Understand the differences between development and production environments
- Create environment-specific Docker Compose configurations
- Use Docker Compose overrides for environment-specific settings
- Implement environment variables for configuration
- Optimize images for production use

## Prerequisites

- Completed Exercise 4: Volumes and Persistence
- Docker and Docker Compose installed on your system

## Instructions

### Step 1: Understanding Environment Differences

Let's start by identifying common differences between development and production environments:

| Aspect | Development | Production |
|--------|-------------|------------|
| Volume mounting | Bind mounts for live code changes | Named volumes for persistence |
| Debugging tools | Installed | Not installed |
| Environment variables | Development settings | Production settings |
| Ports | Wide exposure for debugging | Minimal exposure |
| Logging | Verbose | Structured, minimal |
| Resources | Unconstrained | Limited, monitored |
| Restart policies | No automatic restart | Automatic restart |
| Health checks | Optional | Required |

### Step 2: Basic Docker Compose Environment Setup

Let's create a simple web application with different configurations:

1. Create a project directory:
   ```bash
   mkdir -p ~/env-demo
   cd ~/env-demo
   ```

2. Create the application structure:
   ```bash
   mkdir -p app
   ```

3. Create a simple web application:
   ```bash
   cat > app/app.js << 'EOF'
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
   EOF
   ```

4. Create a package.json file:
   ```bash
   cat > app/package.json << 'EOF'
   {
     "name": "env-demo-app",
     "version": "1.0.0",
     "description": "Demo app for environment configurations",
     "main": "app.js",
     "scripts": {
       "start": "node app.js",
       "dev": "nodemon app.js"
     },
     "dependencies": {
       "express": "^4.17.1"
     },
     "devDependencies": {
       "nodemon": "^2.0.12"
     }
   }
   EOF
   ```

5. Create a base Dockerfile:
   ```bash
   cat > app/Dockerfile << 'EOF'
   FROM node:14-alpine

   WORKDIR /app

   COPY package*.json ./

   EXPOSE 3000

   CMD ["npm", "start"]
   EOF
   ```

### Step 3: Creating Base and Development Configurations

1. Create a base Docker Compose file:
   ```bash
   cat > docker-compose.yml << 'EOF'
   version: '3'
   services:
     app:
       build: ./app
       ports:
         - "3000:3000"
       environment:
         - NODE_ENV=development
   EOF
   ```

2. Create a development-specific override:
   ```bash
   cat > docker-compose.override.yml << 'EOF'
   version: '3'
   services:
     app:
       command: npm run dev
       volumes:
         - ./app:/app
         - /app/node_modules
       environment:
         - DEBUG=app:*
       ports:
         - "9229:9229"  # Node.js debugging port
   EOF
   ```

By default, Docker Compose reads docker-compose.yml and docker-compose.override.yml, so development settings are automatically applied.

3. Start the application in development mode:
   ```bash
   docker-compose up -d
   ```

4. Access the application:
   ```bash
   curl http://localhost:3000
   ```

### Step 4: Creating a Production Configuration

1. Create a production-specific override:
   ```bash
   cat > docker-compose.prod.yml << 'EOF'
   version: '3'
   services:
     app:
       build:
         context: ./app
         dockerfile: Dockerfile.prod
       environment:
         - NODE_ENV=production
       restart: always
       deploy:
         resources:
           limits:
             cpus: '0.5'
             memory: 256M
       healthcheck:
         test: ["CMD", "wget", "-qO-", "http://localhost:3000/"]
         interval: 30s
         timeout: 10s
         retries: 3
         start_period: 5s
   EOF
   ```

2. Create a production-optimized Dockerfile:
   ```bash
   cat > app/Dockerfile.prod << 'EOF'
   FROM node:14-alpine AS build

   WORKDIR /app

   COPY package*.json ./
   RUN npm ci --only=production

   COPY . .

   # Use a smaller base image for production
   FROM node:14-alpine

   WORKDIR /app

   COPY --from=build /app .

   # Run as non-root user for better security
   USER node

   EXPOSE 3000

   # Health check
   HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
     CMD wget -qO- http://localhost:3000/ || exit 1

   CMD ["node", "app.js"]
   EOF
   ```

3. Start the application in production mode:
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

4. Access the application:
   ```bash
   curl http://localhost:3000
   ```

Notice the environment now shows as "production".

### Step 5: Using Environment Files

Environment files provide another way to manage configurations:

1. Create a development environment file:
   ```bash
   cat > .env.dev << 'EOF'
   PORT=3000
   NODE_ENV=development
   DB_HOST=dev-db
   DEBUG=app:*
   EOF
   ```

2. Create a production environment file:
   ```bash
   cat > .env.prod << 'EOF'
   PORT=3000
   NODE_ENV=production
   DB_HOST=prod-db.example.com
   LOG_LEVEL=error
   EOF
   ```

3. Create a Docker Compose file that uses environment files:
   ```bash
   cat > docker-compose.env-file.yml << 'EOF'
   version: '3'
   services:
     app:
       build: ./app
       ports:
         - "${PORT}:${PORT}"
       env_file:
         - .env.${ENV:-dev}
   EOF
   ```

4. Start the application with different environment files:
   ```bash
   # Development (default)
   ENV=dev docker-compose -f docker-compose.env-file.yml up -d
   
   # Production
   ENV=prod docker-compose -f docker-compose.env-file.yml up -d
   ```

### Step 6: Multi-Container Environment-Specific Configuration

Let's create a more complex setup with a web application and database:

1. Create a base Docker Compose file:
   ```bash
   cat > docker-compose.multi.yml << 'EOF'
   version: '3'
   services:
     app:
       build: ./app
       ports:
         - "3000:3000"
       environment:
         - NODE_ENV=${NODE_ENV:-development}
         - DB_HOST=db
       depends_on:
         - db
     
     db:
       image: postgres:13-alpine
       environment:
         - POSTGRES_PASSWORD=example
         - POSTGRES_DB=demo
   EOF
   ```

2. Create a development override:
   ```bash
   cat > docker-compose.multi.dev.yml << 'EOF'
   version: '3'
   services:
     app:
       volumes:
         - ./app:/app
         - /app/node_modules
       command: npm run dev
     
     db:
       ports:
         - "5432:5432"  # Expose DB port in development
       volumes:
         - db-dev-data:/var/lib/postgresql/data

   volumes:
     db-dev-data:
   EOF
   ```

3. Create a production override:
   ```bash
   cat > docker-compose.multi.prod.yml << 'EOF'
   version: '3'
   services:
     app:
       restart: always
       deploy:
         replicas: 2
         resources:
           limits:
             cpus: '0.5'
             memory: 256M
     
     db:
       restart: always
       volumes:
         - db-prod-data:/var/lib/postgresql/data
       deploy:
         resources:
           limits:
             cpus: '1.0'
             memory: 512M
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U postgres"]
         interval: 10s
         timeout: 5s
         retries: 3

   volumes:
     db-prod-data:
   EOF
   ```

4. Start the application in different environments:
   ```bash
   # Development
   docker-compose -f docker-compose.multi.yml -f docker-compose.multi.dev.yml up -d
   
   # Production
   NODE_ENV=production docker-compose -f docker-compose.multi.yml -f docker-compose.multi.prod.yml up -d
   ```

### Step 7: Practical Environment-Specific Deployment

Let's create a practical web application with different settings for development and production:

1. Create a docker-compose.yml file for a React frontend and Node.js backend:
   ```bash
   cat > docker-compose.practical.yml << 'EOF'
   version: '3'
   services:
     frontend:
       build:
         context: ./frontend
         dockerfile: Dockerfile.${NODE_ENV:-dev}
       depends_on:
         - backend
     
     backend:
       build:
         context: ./backend
         dockerfile: Dockerfile.${NODE_ENV:-dev}
       environment:
         - NODE_ENV=${NODE_ENV:-development}
       depends_on:
         - db
     
     db:
       image: postgres:13-alpine
       environment:
         - POSTGRES_PASSWORD=example
         - POSTGRES_DB=myapp
       volumes:
         - db-data:/var/lib/postgresql/data

   volumes:
     db-data:
   EOF
   ```

2. Create development and production profiles:
   ```bash
   cat > docker-compose.practical.dev.yml << 'EOF'
   version: '3'
   services:
     frontend:
       volumes:
         - ./frontend:/app
         - /app/node_modules
       ports:
         - "3000:3000"  # React dev server
     
     backend:
       volumes:
         - ./backend:/app
         - /app/node_modules
       ports:
         - "5000:5000"  # API port
         - "9229:9229"  # Debug port
       environment:
         - DEBUG=app:*
     
     db:
       ports:
         - "5432:5432"
   EOF
   ```

   ```bash
   cat > docker-compose.practical.prod.yml << 'EOF'
   version: '3'
   services:
     frontend:
       restart: always
       # In production, frontend is served by nginx
       ports:
         - "80:80"
     
     backend:
       restart: always
       ports:
         - "5000:5000"
       environment:
         - NODE_ENV=production
     
     db:
       restart: always
       # DB port not exposed in production
   EOF
   ```

3. Create a script to start the appropriate environment:
   ```bash
   cat > start-app.sh << 'EOF'
   #!/bin/bash
   
   ENV=${1:-dev}
   
   if [ "$ENV" = "dev" ]; then
     echo "Starting development environment..."
     export NODE_ENV=development
     docker-compose -f docker-compose.practical.yml -f docker-compose.practical.dev.yml up -d
   elif [ "$ENV" = "prod" ]; then
     echo "Starting production environment..."
     export NODE_ENV=production
     docker-compose -f docker-compose.practical.yml -f docker-compose.practical.prod.yml up -d
   else
     echo "Unknown environment: $ENV"
     echo "Usage: ./start-app.sh [dev|prod]"
     exit 1
   fi
   EOF
   
   chmod +x start-app.sh
   ```

### Step 8: Cleaning Up

Clean up all resources:

```bash
docker-compose down
docker-compose -f docker-compose.env-file.yml down
docker-compose -f docker-compose.multi.yml -f docker-compose.multi.dev.yml down -v
docker-compose -f docker-compose.multi.yml -f docker-compose.multi.prod.yml down -v
```

## Discussion

Consider these points:
- How do development and production container configurations differ in your projects?
- What security considerations should be implemented in production that may not be necessary in development?
- How can you ensure that your development environment closely matches production?
- What tools and techniques can help debug issues that appear in production but not in development?

## Conclusion

In this exercise, you've learned how to configure Docker Compose for different environments. You've implemented:

1. Environment-specific Docker Compose overrides
2. Multiple Dockerfiles optimized for different environments
3. Environment variables and env files for configuration
4. Production-specific settings like health checks and restart policies
5. Resource constraints for production deployments

These techniques enable you to maintain consistency across environments while optimizing for the specific needs of development and production.

## Next Steps

Now that you've completed all five exercises in the Docker Compose section, you have a solid foundation in container orchestration with Docker Compose. Consider exploring:

- Docker Swarm for native Docker clustering
- Kubernetes for more advanced container orchestration
- CI/CD pipelines with Docker
- Monitoring and logging solutions for containers
