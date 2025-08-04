# Exercise 1: Introduction to Docker Compose

## Introduction

Docker Compose is a tool for defining and running multi-container Docker applications. It uses a YAML file to configure application services, networks, and volumes, simplifying the process of managing complex applications with multiple containers.

## Objectives

- Understand the purpose and structure of Docker Compose files
- Learn the basic syntax of docker-compose.yml
- Run a simple multi-container application using Docker Compose
- Understand the relationship between services in Docker Compose

## Prerequisites

- Completed Part 1: Working with Dockerfiles
- Docker and Docker Compose installed on your system

## Instructions

### Step 1: Understanding Docker Compose

Docker Compose solves several problems:

- Defines multi-container applications in a single file
- Manages the entire application lifecycle (start, stop, rebuild)
- Creates isolated environments for applications
- Simplifies networking between containers
- Manages volumes and other resources

### Step 2: Exploring Docker Compose File Format

Let's examine a basic `docker-compose.yml` file:

```bash
cd ~/docker-hands-on/building_images/compose
cat docker-compose.yml
```

You should see something like:

```yaml
version: '3'
services:
  web:
    build: .
    ports:
      - "5000:5000"
  redis:
    image: "redis:alpine"
```

Key components:

- `version`: The Compose file format version
- `services`: The containers that make up your application
- `build`: Specifies the build context for creating a custom image
- `ports`: Maps host ports to container ports
- `image`: Specifies an existing Docker image to use

> [!NOTE]
>
> The version field in docker-compose was deprecated with the introduction of Docker Compose V2 in 2021. With Compose V2, the version field is no longer required as Docker automatically uses the latest supported format. You can safely remove it from your compose file when using newer Docker versions, though it's still supported for backward compatibility.

### Step 3: Understanding the Application

This compose file sets up a simple web application with Redis. Let's look at the web application code:

```bash
cat app.py
```

The application is a simple Flask web app that uses Redis to count visits.

### Step 4: Running the Application with Docker Compose

Start the application:

```bash
docker compose up -d
```

This command:

1. Creates a network for your application
2. Builds the web image if needed
3. Pulls the redis:alpine image if needed
4. Starts containers for each service

Check that containers are running:

```bash
docker compose ps
```

Access the application:

```bash
curl http://localhost:5000
```

Each time you refresh, the counter should increase.

### Step 5: Working with Services

Docker Compose provides several commands to work with your services:

```bash
# View container logs
docker compose logs

# View logs for a specific service
docker compose logs web

# Follow logs (like tail -f)
docker compose logs -f

# Run a command in a service container
docker compose exec web python
```

### Step 6: Stopping and Cleaning Up

Stop the application:

```bash
docker compose stop
```

Remove the containers:

```bash
docker compose down
```

To also remove the volumes:

```bash
docker compose down -v
```

### Step 7: Creating Your Own Compose File

Let's create a simple two-container setup:

1. Change to the directoty with the Node.js version of the website treacker

    Note this docker compose file uses a named volume.

    ```bash
    cd  ~/docker-hands-on/building_images/examples/my-compose-app
    ```

2. Start the application:

   ```bash
   docker compose up -d
   ```

3. Access your application:

   ```bash
   curl http://localhost:3000
   ```

## Discussion

Consider these points:

- How does Docker Compose simplify container orchestration?
- What's the difference between using `build` vs `image` in a service definition?
- How does service discovery work in Docker Compose?
- When would you use Docker Compose instead of individual docker commands?

## Next Steps

In the next exercise, you'll learn more about defining services in Docker Compose and explore additional configuration options.
