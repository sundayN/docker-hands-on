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
   cd ~/docker-hands-on/building_images/examples/network-demo
   ```

2. Run the services:

   ```bash
   docker compose up
   ```

Notice how `service1` can ping the other services using their service names as hostnames. This automatic DNS resolution is a key feature of Docker's networking.

### Step 2: Creating Custom Networks

Review a more complex network setup in `docker-compose.networks.yml`:

1. Run the services:

   ```bash
   docker compose -f docker-compose.networks.yml up -d
   ```

2. Test connectivity between services:

   ```bash
   # Frontend can reach backend
   docker compose -f docker-compose.networks.yml exec frontend ping -c 2 backend
   
   # Backend can reach database
   docker compose -f docker-compose.networks.yml exec backend ping -c 2 database
   
   # Frontend cannot reach database
   docker compose -f docker-compose.networks.yml exec frontend ping -c 2 database
   ```

The last command should fail because `frontend` and `database` are on separate networks, with no direct connection between them.

### Step 3: Network Drivers

Docker supports multiple network drivers. Let's explore them in `docker-compose.drivers.yml`:

1. Common network drivers:
   - `bridge`: Default isolated network on the host
   - `host`: Uses the host's networking directly (no isolation)
   - `none`: No networking
   - `overlay`: For swarm services across multiple Docker hosts

### Step 4: Understanding Service Dependencies

Docker Compose dependencies control startup order but don't wait for services to be "ready." Let's explore this in `docker-compose.depends.yml`:

1. Run the services:

   ```bash
   docker compose -f docker-compose.depends.yml up
   ```

Notice that `web` starts after `api`, but `api` isn't ready when `web` tries to connect. `depends_on` only guarantees startup order, not readiness.

### Step 5: Implementing Health Checks and Condition

For services that need to wait for others to be fully ready, we can use health checks and conditions in `docker-compose.healthcheck.yml`:

1. Run the services:

   ```bash
   docker compose -f docker-compose.healthcheck.yml up
   ```

Now `web` will wait until `api` is truly ready before attempting to connect.

### Step 6: Practical Network Application

Let's create a more practical example with a web application, API, and database:

1. Create a new directory for this application:

   ```bash
   cd ~/docker-hands-on/building_images/examples/network-app-demo
   ```

2. Start the application:

   ```bash
   docker compose up -d
   ```

3. Access the application at http://localhost:8080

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
   docker compose exec api nslookup db
   
   # Check connectivity
   docker compose exec api ping db
   
   # Check if port is open
   docker compose exec api nc -zv db 5432
   ```

3. View network connection details:

   ```bash
   docker compose exec api netstat -tuln
   ```

### Step 8: Cleaning Up

Clean up all resources:

```bash
docker compose down -v
cd ../network-demo
docker compose down
docker compose -f docker-compose.networks.yml down
docker compose -f docker-compose.drivers.yml down
docker compose -f docker-compose.depends.yml down
docker compose -f docker-compose.healthcheck.yml down
```

## Discussion

Consider these points:

- How does Docker's automatic DNS resolution simplify container communication?
- What are the security benefits of using multiple isolated networks?
- When would you use the host network driver instead of the default bridge?
- What strategies can you use to ensure services only start when their dependencies are truly ready?

## Example Answers

### How does Docker's automatic DNS resolution simplify container communication?

Docker's automatic DNS resolution eliminates the need to hardcode IP addresses in your applications. Containers can communicate with each other using service names as hostnames, regardless of their actual IP addresses which may change when containers are recreated. This built-in DNS system makes container networking more flexible and resilient, allowing for easier scaling, replacement, and redeployment of services without configuration changes.

### What are the security benefits of using multiple isolated networks?

Multiple isolated networks implement the principle of least privilege for network access:

- Containers only have access to services they explicitly need
- Sensitive services (like databases) can be isolated from public-facing components
- Network segmentation limits the blast radius of potential security breaches

### When would you use the host network driver instead of the default bridge?

The host network driver is appropriate when:

- Maximum network performance is required (eliminates network translation overhead)
- The container needs to access specific host network interfaces directly
- The service requires a large number of ports to be accessible
- Specialized network configurations that aren't supported in bridge networks are needed
- Running networking monitoring or security tools that need to inspect host traffic

Note that host networking reduces container isolation and may create port conflicts.

### What strategies can you use to ensure services only start when their dependencies are truly ready?

Effective dependency management strategies include:

- Implementing health checks with appropriate test commands, intervals, and retries
- Using condition dependencies (`depends_on` with `condition: service_healthy`)
- Building retry logic into your application code

## Next Steps

In the next exercise, you'll learn about managing data with volumes and persistence in Docker Compose.
