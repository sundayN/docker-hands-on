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

### Step 2: Using Development Configuration

Review the simple web application with different configurations:

1. Inspect the project directory:

   ```bash
   cd ~/docker-hands-on/building_images/examples/env-demo
   ```

    - `docker-compose.yml`: base configuration that is shared across environments.
    - `docker-compose.override.yml`: development-specific settings.

    By default, Docker Compose reads `docker-compose.yml `and `docker-compose.override.yml`, so development settings are automatically applied.

2. Start the application in development mode:

   ```bash
   docker compose up -d
   ```

3. Access the application:

   ```bash
   curl http://localhost:3000
   ```

### Step 3: Using a Production Configuration

1. Review a production-specific override:

   - docker-compose.prod.yml
   - app/Dockerfile.prod

2. Start the application in production mode:

   ```bash
   docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

3. Access the application:

   ```bash
   curl http://localhost:3000
   ```

Notice the environment now shows as "production".

### Step 4: Using Environment Files

Environment files provide another way to manage configurations:

1. Review the environment file and docker compose:

    - .env.dev
    - .env.prod
    - docker-compose.env-file.yml


2. Start the application with different environment files:

   ```bash
   # Development (default)
   ENV=dev docker compose -f docker-compose.env-file.yml up -d
   
   # Production
   ENV=prod docker compose -f docker-compose.env-file.yml up -d
   ```

### Step 5: Multi-Container Environment-Specific Configuration

Let's create a more complex setup with a web application and database:

1. Review the multi container/ env files

    - `docker-compose.multi.yml`: base compose
    - `docker-compose.multi.dev.yml`: development override
    - `docker-compose.multi.prod.yml`  production override

2. Start the application in different environments:

   ```bash
   # Development
   docker compose -f docker-compose.multi.yml -f docker-compose.multi.dev.yml up -d
   
   # Production
   NODE_ENV=production docker compose -f docker-compose.multi.yml -f docker-compose.multi.prod.yml up -d
   ```

### Step 7: Cleaning Up

Clean up all resources:

```bash
docker compose down
docker compose -f docker-compose.env-file.yml down
docker compose -f docker-compose.multi.yml -f docker-compose.multi.dev.yml down -v
docker compose -f docker-compose.multi.yml -f docker-compose.multi.prod.yml down -v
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
