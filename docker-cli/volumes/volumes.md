
# Docker Volumes: Hands-on Lab

## Introduction

Docker volumes provide persistent storage for containers, addressing the ephemeral nature of container storage. When containers are removed, their internal data is typically lost. Volumes solve this problem by allowing you to persist data outside the container lifecycle. This lab explores how Docker implements different volume types and how to manage persistent data across containers.

## Lab Objectives

By the end of this lab, you will:

- Understand the different storage options in Docker (volumes, bind mounts, tmpfs)
- Learn how to create and manage Docker volumes
- Share data between containers using volumes
- Implement data persistence across container restarts and removals
- Use volume drivers for specialized storage needs
- Apply best practices for managing container data

## Part 1: Understanding Docker Storage Options

Docker offers three main storage options:

### 1.1 Docker Volumes

Docker-managed volumes stored in `/var/lib/docker/volumes/` on the host:

```sh
# Create a named volume
docker volume create my-data

# List all volumes
docker volume ls

# Inspect a volume
docker volume inspect my-data
```

### 1.2 Bind Mounts

Link a container directory to any location on the host filesystem:

```sh
# Mount a host directory to a container
mkdir ~/host-data
echo "Host data file" > ~/host-data/test.txt
docker run -it --mount type=bind,source=~/host-data,target=/app-data alpine sh
```

### 1.3 tmpfs Mounts

Store data in the host's memory only:

```sh
# Create a container with a tmpfs mount
docker run -it --mount type=tmpfs,destination=/app-temp alpine sh
```

## Part 2: Working with Docker Volumes

### 2.1 Creating and Using Volumes

```sh
# Create a named volume
docker volume create data-vol

# Run a container with this volume
docker run -d --name mysql-db \
  --volume data-vol:/var/lib/mysql \
  -e MYSQL_ROOT_PASSWORD=secret \
  mysql:5.7
```

### Exercise: Data Persistence with Volumes

In this exercise, you'll see how volumes maintain data even when containers are removed.

#### Step 1: Create a container with a volume

```sh
# Create a volume
docker volume create persist-vol

# Start a container with the volume
docker run -it --name vol-demo \
  --volume persist-vol:/data \
  alpine sh

# Inside the container, create a file
echo "This data will persist" > /data/persistent.txt
exit
```

#### Step 2: Remove the container and verify data persistence

```sh
# Remove the original container
docker rm vol-demo

# Create a new container using the same volume
docker run -it --name vol-demo2 \
  --volume persist-vol:/data \
  alpine sh

# Check if the file still exists
cat /data/persistent.txt
exit
```

#### Key Takeaways - Persistant Data

1. Data in Docker volumes persists beyond the container lifecycle
2. Volumes are managed independently from containers
3. Multiple containers can use the same volume (sequentially or simultaneously)

## Part 3: Sharing Data Between Containers

### 3.1 Creating Shared Volumes

```sh
# Create a volume for sharing
docker volume create shared-vol

# Start a container that writes data
docker run -d --name writer \
  --volume shared-vol:/shared-data \
  alpine sh -c 'while true; do date >> /shared-data/timestamps.txt; sleep 10; done'
```

### 3.2 Accessing Shared Data

```sh
# Start another container that reads the shared data
docker run -it --name reader \
  --volume shared-vol:/shared-data \
  alpine sh -c 'tail -f /shared-data/timestamps.txt'
```

### Exercise: Creating a Data Processing Pipeline

In this exercise, you'll create a simple data processing pipeline using shared volumes.

#### Step 1: Create a shared volume

```sh
docker volume create pipeline-vol
```

#### Step 2: Create a data generator container

```sh
docker run -d --name data-generator \
  --volume pipeline-vol:/pipeline \
  alpine sh -c 'for i in $(seq 1 100); do echo "Raw data $i" > /pipeline/data-$i.txt; sleep 1; done'
```

#### Step 3: Create a processor container

```sh
docker run -d --name data-processor \
  --volume pipeline-vol:/pipeline \
  alpine sh -c 'while true; do for f in /pipeline/data-*.txt; do [[ -f "$f" ]] && cat "$f" | tr "[:lower:]" "[:upper:]" > "${f%.txt}.processed" && rm "$f"; done; sleep 2; done'
```

#### Step 4: Create a results viewer

```sh
docker run -it --name results-viewer \
  --volume pipeline-vol:/pipeline \
  alpine sh -c 'ls -l /pipeline/*.processed; cat /pipeline/*.processed | wc -l'
```

#### Key Takeaways - Sharing

1. Volumes enable efficient data passing between containers
2. Each container can access the volume with different permissions
3. Containers can process the same data without duplicating it

## Part 4: Bind Mounts for Development

### 4.1 Using Bind Mounts for Live Code Updates

```sh
# Create a project directory
mkdir ~/my-project
echo "console.log('Hello from bind mount');" > ~/my-project/app.js

# Run container with bind mount
docker run -it --name dev-env \
  --mount type=bind,source=~/my-project,target=/app \
  node:alpine sh

# Inside the container, run the application
cd /app
node app.js
```

### Exercise: Live Development Environment

In this exercise, you'll set up a live development environment with code updates.

#### Step 1: Create a simple web application

```sh
mkdir ~/web-app
cat > ~/web-app/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
  <title>Docker Volumes Demo</title>
</head>
<body>
  <h1>Hello from the host!</h1>
  <p>This file is on your host machine</p>
</body>
</html>
EOF
```

#### Step 2: Start a web server with a bind mount

```sh
docker run -d --name web-server \
  -p 8080:80 \
  --mount type=bind,source=~/web-app,target=/usr/share/nginx/html \
  nginx
```

#### Step 3: Test the web server

```sh
# Access the web page
curl http://localhost:8080
```

#### Step 4: Update the source code on the host

```sh
# Modify the HTML file
cat > ~/web-app/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
  <title>Docker Volumes Demo</title>
</head>
<body>
  <h1>Hello from the host!</h1>
  <p>This file was updated while the container was running</p>
  <p>The changes appear immediately without restarting the container</p>
</body>
</html>
EOF
```

#### Step 5: Verify the changes

```sh
# Access the web page again to see updates
curl http://localhost:8080
```

#### Key Takeaways:

1. Bind mounts enable real-time code updates during development
2. Changes on the host are immediately available in the container
3. No need to rebuild or restart containers for code changes

## Part 5: Understanding Volume Drivers

Docker supports various volume drivers for different storage backends:

### 5.1 Local Driver (Default)

```sh
# Create a local volume
docker volume create --driver local local-vol
```

### 5.2 Third-Party Volume Drivers

```sh
# Example with NFS (requires nfs-common on the host)
docker volume create --driver local \
  --opt type=nfs \
  --opt o=addr=192.168.1.1,rw \
  --opt device=:/path/to/export \
  nfs-vol
```

### Exercise: Comparing Volume Performance

In this exercise, you'll compare the performance of different volume types.

#### Step 1: Create different volume types

```sh
# Create a regular volume
docker volume create perf-vol

# Create a tmpfs mount (memory-based)
# This is done at container creation time
```

#### Step 2: Test write performance

```sh
# Test with regular volume
docker run --rm \
  --volume perf-vol:/data \
  alpine sh -c 'time dd if=/dev/zero of=/data/test bs=1M count=100 oflag=direct'

# Test with tmpfs (memory) mount
docker run --rm \
  --mount type=tmpfs,destination=/data \
  alpine sh -c 'time dd if=/dev/zero of=/data/test bs=1M count=100 oflag=direct'

# Test with container's filesystem (for comparison)
docker run --rm \
  alpine sh -c 'time dd if=/dev/zero of=/tmp/test bs=1M count=100 oflag=direct'
```

#### Key Takeaways:

1. Different volume types have different performance characteristics
2. tmpfs (memory) is typically fastest but doesn't persist
3. Host-mounted volumes balance persistence and performance
4. Container filesystem storage is lost when containers are removed

## Part 6: Volume Backup and Restore (Optional)

### 6.1 Backing Up a Volume

```sh
# Create a test volume with data
docker volume create backup-test
docker run --rm \
  --volume backup-test:/data \
  alpine sh -c 'echo "Important data" > /data/important.txt'

# Backup the volume
docker run --rm \
  --volume backup-test:/source:ro \
  --mount type=bind,source=$(pwd),target=/backup \
  alpine tar -czf /backup/volume-backup.tar.gz -C /source .
```

### 6.2 Restoring a Volume

```sh
# Create a new volume
docker volume create backup-restore

# Restore from backup
docker run --rm \
  --volume backup-restore:/target \
  --mount type=bind,source=$(pwd),target=/backup \
  alpine sh -c 'tar -xzf /backup/volume-backup.tar.gz -C /target'

# Verify the restored data
docker run --rm \
  --volume backup-restore:/data \
  alpine cat /data/important.txt
```

### Exercise: Database Backup and Restore

In this exercise, you'll back up and restore a MySQL database using volumes.

#### Step 1: Create a database with sample data

```sh
# Create a volume for MySQL data
docker volume create mysql-data

# Start MySQL with this volume
docker run -d --name mysql-db \
  --volume mysql-data:/var/lib/mysql \
  -e MYSQL_ROOT_PASSWORD=secret \
  -e MYSQL_DATABASE=testdb \
  mysql:5.7

# Wait for MySQL to start
sleep 20

# Create a test table with data
docker exec mysql-db mysql -u root -psecret testdb -e "
CREATE TABLE users (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(50));
INSERT INTO users (name) VALUES ('Alice'), ('Bob'), ('Charlie');
"

# Verify the data exists
docker exec mysql-db mysql -u root -psecret testdb -e "SELECT * FROM users;"
```

#### Step 2: Back up the database volume

```sh
# Stop the MySQL container (to ensure data consistency)
docker stop mysql-db

# Backup the volume
docker run --rm \
  --volume mysql-data:/var/lib/mysql:ro \
  --mount type=bind,source=$(pwd),target=/backup \
  alpine tar -czf /backup/mysql-backup.tar.gz -C /var/lib/mysql .

# Restart MySQL
docker start mysql-db
```

#### Step 3: Simulate a disaster and restore

```sh
# Remove the original MySQL container and volume
docker rm -f mysql-db
docker volume rm mysql-data

# Create a new volume
docker volume create mysql-restored

# Restore from backup
docker run --rm \
  --volume mysql-restored:/var/lib/mysql \
  --mount type=bind,source=$(pwd),target=/backup \
  alpine sh -c 'tar -xzf /backup/mysql-backup.tar.gz -C /var/lib/mysql'

# Start a new MySQL container with the restored data
docker run -d --name mysql-restored \
  --volume mysql-restored:/var/lib/mysql \
  -e MYSQL_ROOT_PASSWORD=secret \
  mysql:5.7

# Wait for MySQL to start
sleep 20

# Verify the data was restored
docker exec mysql-restored mysql -u root -psecret testdb -e "SELECT * FROM users;"
```

#### Key Takeaways:

1. Volumes can be backed up by creating archives of their contents
2. Backups can be restored to new volumes
3. This approach works for any application data, including databases
4. Proper backups are essential for data durability

## Part 7: Volume Cleanup and Management

### 7.1 Removing Unused Volumes

```sh
# List all volumes
docker volume ls

# Remove a specific volume
docker volume rm my-volume

# Remove all unused volumes
docker volume prune
```

### 7.2 Volume Lifecycle Management

```sh
# Create a container with an anonymous volume
docker run -d --name temp-data \
  -v /app-data \
  alpine sleep 1000

# Remove container and its volumes
docker rm -v temp-data
```

### Exercise: Volume Lifecycle Automation

In this exercise, you'll create a script to manage volume lifecycle.

#### Step 1: Create a volume management script

```sh
chmod +x volume-manager.sh
```

#### Step 2: Use the script to manage volumes

```sh
# Create test volumes
./volume-manager.sh create test-vol1
./volume-manager.sh create test-vol2

# Add data to volumes
docker run --rm -v test-vol1:/data alpine sh -c "dd if=/dev/zero of=/data/file1 bs=1M count=10"
docker run --rm -v test-vol2:/data alpine sh -c "dd if=/dev/zero of=/data/file2 bs=1M count=20"

# List volumes with details
./volume-manager.sh list

# Clean up unused volumes
./volume-manager.sh clean
```

#### Key Takeaways:

1. Regular volume management prevents disk space issues
2. Automation helps maintain volume hygiene
3. `-v` flag with `docker rm` removes anonymous volumes
4. Named volumes persist until explicitly removed

## Summary

In this lab, you learned:

- The three main Docker storage options: volumes, bind mounts, and tmpfs
- How to create and manage Docker volumes
- Methods for sharing data between containers
- Techniques for backing up and restoring volume data
- Best practices for volume lifecycle management
- Performance characteristics of different storage options

Docker volumes are essential for persistent data management in containerized applications. They provide the necessary separation between ephemeral containers and persistent data, enabling stateful applications in Docker environments.

## Additional Resources

- [Docker Volumes Documentation](https://docs.docker.com/storage/volumes/)
- [Docker Bind Mounts Documentation](https://docs.docker.com/storage/bind-mounts/)
- [Docker tmpfs Mounts Documentation](https://docs.docker.com/storage/tmpfs/)
- [Docker Volume Plugins](https://docs.docker.com/engine/extend/plugins_volume/)
