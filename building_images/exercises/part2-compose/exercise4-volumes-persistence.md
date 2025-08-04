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

1. Inspect the project directory:

   ```bash
   cd ~/docker-hands-on/building_images/examples/volume-demo
   ```

2. Start the container:

   ```bash
   docker compose -f docker-compose.volume.yml up -d
   ```

3. Create a test table and insert data:

  ```bash
  docker compose -f docker-compose.volume.yml exec -T db psql -U postgres < init-data.sql
  ```


4. Stop and remove the container:

   ```bash
   docker compose -f docker-compose.volume.yml down
   ```

5. Start the container again:

   ```bash
   docker compose -f docker-compose.volume.yml up -d
   ```

6. Verify the data is still there:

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

1. Inspect the`docker-compose.bind.yml` and the HTML file in the web-app/. folder

2. Start the container:

   ```bash
   docker compose -f docker-compose.bind.yml up -d
   ```

3. Access the web application:

   ```bash
   curl http://localhost:8080
   ```

4. Modify the file on your host or in VScode:

   ```bash
   echo "<h2>This change is immediately visible!</h2>" >> web-app/index.html
   ```

5. Access the application again to see the change:

   ```bash
   curl http://localhost:8080
   ```

The change is immediately visible without rebuilding or restarting the container.

### Step 5: Volume Types in a Multi-Container Application

Let's create a more realistic example with different volume types:

1. Review the `docker-compose.multi.yml` for a web application with database:

2. Start the application:

   ```bash
   docker compose -f docker-compose.multi.yml up -d
   ```

3. Access the application:

   ```bash
   curl http://localhost:3000/data
   ```

This example demonstrates:

- A named volume for database data persistence
- A bind mount for the application code (development workflow)
- A bind mount for database initialization scripts

### Step 6: Volume Drivers

Docker supports volume drivers for specialized storage needs. Let's demonstrate the local driver with options:

1. Review the `docker-compose.drivers.yml` << 'EOF'

2. Create the local directory and run the container:

    ```bash
    mkdir -p local-driver-data
    docker compose -f docker-compose.drivers.yml up
    ```

3. Confirm that the contents of the `service: app` are in the `local-driver-data` folder.

What do you expect to happen to the data when the volume is deleted?

or more information onf Volume driver otions Refer th the [Use a volome driver](https://docs.docker.com/engine/storage/volumes/#use-a-volume-driver) in the official documentation

### Step 7: Volume Backup and Restore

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

<details>
<summary> <h2>Sample answers </h2></summary>

### Named Volumes vs. Bind Mounts

- **Named volumes** are best for:
  - Production environments where data persistence is needed
  - When the exact location of data on the host isn't important
  - When you need Docker to manage the data lifecycle
  - When you want portability across different hosts

- **Bind mounts** are ideal for:
  - Development workflows where you need to edit files in real-time
  - When you need to access specific files/directories on the host
  - Sharing configuration files between host and containers
  - When the host file location is important

### Security Implications

- **Named volumes**:
  - More secure since they're managed by Docker
  - Isolated from other host processes
  - Better container-to-host isolation
  - Easier to apply volume-specific permissions

- **Bind mounts**:
  - Expose host filesystem to containers
  - Risk of container processes modifying critical host files
  - Can create permission conflicts between host and container users
  - May inadvertently expose sensitive host data

### Volume Permissions

- Container processes run as specific users, which affects volume access
- Permission issues commonly occur when:
  - Host and container users have different UIDs/GIDs
  - Volumes mounted from hosts with different permission models
  - Applications inside containers expect specific ownership patterns
- Solutions include:
  - Setting appropriate user/group in Dockerfile
  - Using `user` directive in compose files
  - Setting permissions explicitly in entrypoint scripts
  - Using volume options like `:z` and `:Z` for SELinux contexts

### Backup Strategies for Production

- **Consistent backups**:
  - Use database-aware tools (like `pg_dump` for PostgreSQL)
  - Implement application-level consistency mechanisms
  
- **Regular backup methods**:
  - Scheduled container-based backup jobs
  - Volume snapshots (if supported by volume driver)
  - Host-level backups of volume directories
  
- **Advanced approaches**:
  - Replication across multiple volume instances
  - Cloud provider snapshot mechanisms
  - Integration with enterprise backup systems
  - Automated testing of backup restoration

</details>

The choice of strategy depends on your recovery time objectives (RTO) and recovery point objectives (RPO) for the specific application.


## Next Steps

In the next exercise, you'll learn about configuring Docker Compose for different environments.
