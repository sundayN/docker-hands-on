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
   cd ~/docker-hands-on/building_images/examples//services-demo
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
docker compose up -d
```

This will:

1. Create a network for your application
2. Build the API image
3. Pull the nginx:alpine and postgres:13 images if needed
4. Start all three services

### Step 4: Inspecting the Application

1. Check the status of all services:

   ```bash
   docker compose ps
   ```

2. View the logs:

   ```bash
   docker compose logs
   ```

3. Access the application:

   - Open http://localhost:8080 in your browser
   - This should show the frontend with API and database status

### Step 5: Advanced Service Configuration

Inspect the `docker-compose.extended.yml` to include more configuration options:

Key additions:

- `restart: unless-stopped`: Container restart policy
- `healthcheck`: Container health checks
- `deploy: resources: limits`: Resource constraints
- `build: context: ./api`: Explicit build context

1. Run the services:

   ```bash
   docker compose -f docker-compose.extended.yml up -d
   ```

2. View the logs:

   ```bash
   docker compose -f docker-compose.extended.yml logs
   ```

3. Delete the application.

   ```bash
   docker compose -f docker-compose.extended.yml down -v
   ```

### Step 6: Service Networks

You can explicitly configure networks for your services in the ` docker-compose.networks.yml`:

This creates isolated network segments, enhancing security by ensuring services only connect to what they need.

1. Run the services:

   ```bash
   docker compose -f docker-compose.networks.yml up -d
   ```

2. View the logs:

   ```bash
   docker compose -f docker-compose.networks.yml logs
   ```

3. Delete the application.

   ```bash
   docker compose -f docker-compose.networks.yml down -v
   ```

### Step 7: Using Environment Files

Instead of specifying environment variables directly in `docker-compose.env-files.yml`, you can use environment files:

1. Run the services:

   ```bash
   docker compose -f docker-compose.env-files..yml up -d
   ```

2. View the logs:

   ```bash
   docker compose -f docker-compose.env-files..yml logs
   ```

3. Delete the application.

   ```bash
   docker compose -f docker-compose.env-files..yml down -v
   ```

### Step 8: Cleaning Up

When you're done, stop and remove the containers:

```bash
docker compose down -v
```

## Discussion

Consider these points:

- What are the advantages of using named volumes versus bind mounts?
- How does the `depends_on` option affect the startup order, and what are its limitations?
- Why might you want to define separate networks for your services?
- What's the difference between `restart: always` and `restart: unless-stopped`?

## Next Steps

In the next exercise, you'll learn about networks and dependencies in Docker Compose.
