# Getting Started with Docker: Your First Commands

## Introduction

Welcome to the Docker hands-on lab! This introductory exercise will familiarize you with fundamental Docker commands and troubleshooting techniques. Docker is a platform that enables developers to build, share, and run applications in containers - lightweight, standalone executable packages that include everything needed to run an application. As you progress through this lab and subsequent exercises, you'll gain practical experience with containerization principles that form the foundation of modern application development and deployment.

## Images vs Containers: Understanding the Difference

Before we dive into commands, it's important to understand two core Docker concepts:

**Docker Image:**

- An image is a read-only template that contains a set of instructions for creating a container
- Think of it as a "snapshot" or blueprint of an application and its environment
- Images include the application code, runtime, libraries, environment variables, and configuration files
- Images are immutable (unchangeable) and can be stored in registries like Docker Hub
- Examples: ubuntu:20.04, nginx:latest, mysql:5.7

**Docker Container:**

- A container is a running instance of an image
- If an image is like a class in programming, a container is like an object created from that class
- Containers are lightweight and isolated but share the host's OS kernel
- Containers are mutable (changeable) - you can modify files inside a running container
- Multiple containers can run from the same image simultaneously
- When a container is removed, changes made to it are lost unless volumes are used

To summarize: Images are the blueprints; containers are the running instances created from those blueprints.

**Visual Representation:**

```mermaid
graph TD
   subgraph "Docker Hub / Registry"
      A1[nginx:latest Image]
      B1[ubuntu:20.04 Image]
      C1[mysql:5.7 Image]
   end
   
   subgraph "Docker Host"
      subgraph "Local Image Storage"
         A2[nginx:latest Image]
         B2[ubuntu:20.04 Image]
         C2[mysql:5.7 Image]
      end
      
      A1 --> A2
      B1 --> B2
      C1 --> C2
      
      A2 --> D[Container 1: <br>Running nginx]
      A2 --> E[Container 2: <br>Another nginx]
      B2 --> F[Container 3: <br>Ubuntu container]
      C2 --> G[Container 4: <br>MySQL Database]
   end
   
   style A1 fill:#6baed6,stroke:#3182bd
   style B1 fill:#6baed6,stroke:#3182bd
   style C1 fill:#6baed6,stroke:#3182bd
   style A2 fill:#6baed6,stroke:#3182bd
   style B2 fill:#6baed6,stroke:#3182bd
   style C2 fill:#6baed6,stroke:#3182bd
   style D fill:#74c476,stroke:#31a354
   style E fill:#74c476,stroke:#31a354
   style F fill:#74c476,stroke:#31a354
   style G fill:#74c476,stroke:#31a354
```

This diagram illustrates how multiple containers can be created from the same image. The images (in blue) are stored in a registry like Docker Hub, and containers (in green) are run from these images on your Docker host.

Images can be local
## Basic Docker Information Commands

Let's begin by exploring some commands that provide information about your Docker environment:

```sh
# Check Docker version and verify installation
docker version  # Shows client and server version information

# Get detailed information about your Docker installation
docker info     # Displays system-wide information
```

## Docker Command Structure

Docker commands follow a consistent pattern:

```sh
docker <command> <sub-command> [options]
```

- `command`: The main Docker object you're working with ( `container`, `image`, `network`, etc. )
- `sub-command`: The action you want to perform
- `options`: Additional flags to modify the command behavior

## Running Your First Container

Now let's run your first container:

```sh
# Run an nginx web server in a container
# --publish 8080:80    Maps port 8080 on your host to port 80 in the container
# --detach           Runs the container in the background
# nginx:latest       The container image to run (nginx web server, latest version)
docker container run --publish 8080:80 --detach nginx:latest
```


> **CONGRATULATIONS!!**
>
> You can now access the web server through yout CLI
>
> ```sh
> curl http://127.0.0.1:8080
> ```

## Container Inspection Commands

Once your container is running, you'll often need to troubleshoot or gather information:

```sh
# List all running containers
docker container ls

# List all containers (including stopped ones)
docker container ls -a

# View processes running inside a container
docker container top {{ CONTAINER_ID_OR_NAME }}

# Get detailed configuration information about a container
docker container inspect {{ CONTAINER_ID_OR_NAME }}

# View real-time performance statistics for all containers
docker container stats

# View logs from a container
docker container logs {{ CONTAINER_ID_OR_NAME }}
```

## Interactive Container Sessions

Sometimes you need to interact directly with a container:

```sh
# Start a new container and connect to its terminal
# -i    Keep STDIN open (interactive)
# -t    Allocate a pseudo-TTY (terminal)
docker container run -it ubuntu bash

# Connect to terminal of an already running container
docker container exec -it {{ CONTAINER_ID_OR_NAME }} bash
```

## Process Status and Container Isolation

Understanding how container processes relate to the host is key to grasping Docker's isolation model. Let's explore this concept with process status commands:

### Practical Demonstration

Try this exercise to see process isolation in action:

1. Start a container that runs a recognizable process:
   ```sh
   docker container run -d --name demo nginx
   ```

2. Find the process on the host:
   ```sh
   ps aux | grep nginx
   ```

3. Note the PID and verify it's the same process:
   ```sh
   docker container top demo
   ```

3. When you're inside a container and run the process status command:
   ```sh
   docker exec -it demo bash
   ps aux

   ```
4. While still in the container run these commands to understand user isolation:

   ```sh
   whoami  # Will show "root"
   id      # Will show uid=0(root)
   touch /testfile  # Works because you're "root" in the container
   ```
5. Exit the container and check user again:

   ```sh
   exit
   whomai
   ```
This demonstrates that containers are not separate virtual machines but processes running on the host with isolation provided by Linux kernel features.

### Discussion: Viewing Processes Inside a Container

You'll see a very limited list of processes, typically just:
- The shell you're running in (like bash)
- The ps command itself
- Perhaps a few other processes depending on what's running in the container

This creates the illusion that the container is a complete, isolated system.

### Discussion Viewing Container Processes from the Host

However, from the host machine, you can see all processes, including those running in containers:

You'll notice that container processes are actually running on the host's process table with their own PIDs. This demonstrates that:

1. Containers share the host's kernel
2. Process isolation is achieved through Linux namespaces
3. What looks like an isolated system from inside the container is actually just a filtered view

### The Root User Illusion

**Key insights about container users:**

- The "root" user inside a container is not the same as the root user on the host
- Container "root" is mapped to a non-privileged user on the host by default
- Container root has full privileges only within the container's namespace
- This user namespace isolation is a key security feature of containers


## Managing Container Lifecycle

Control containers with these basic lifecycle commands:

```sh
# Stop a running container gracefully
docker container stop CONTAINER_ID_OR_NAME

# Start a stopped container
docker container start CONTAINER_ID_OR_NAME

# Restart a container
docker container restart CONTAINER_ID_OR_NAME

# Remove a stopped container
docker container rm CONTAINER_ID_OR_NAME

# Force remove a running container
docker container rm -f CONTAINER_ID_OR_NAME

# Remove all containers (first stopped, then forced)
docker container rm $(docker container ls -aq) 
docker container rm -f $(docker container ls -aq)
```

## Working with Images

Containers are created from images:

```sh
# List available images
docker image ls

# Pull an image from Docker Hub
docker image pull ubuntu:20.04

# Build an image from a Dockerfile
docker image build -t my-app:1.0 .

# Remove an image
docker image rm IMAGE_ID_OR_NAME

# Remove all images (use cautiously)
docker image rm $(docker image ls -aq)

# Remove all unused images (dangling images)
docker image prune -a
```

## Practical Exercise

Now that you understand the basic commands, try the following:

1. Run an Ubuntu container in interactive mode:
   ```sh
   docker container run -it --name my-ubuntu ubuntu bash
   ```

2. Inside the container, update package lists and install curl:
   ```sh
   apt-get update && apt-get install -y curl
   ```

3. Test curl by fetching a website:
   ```sh
   curl https://example.com
   ```

4. Exit the container by typing `exit`

5. Start the container again and reconnect to it:
   ```sh
   docker container start my-ubuntu
   docker container exec -it my-ubuntu bash
   ```

6. Clean up:
   ```sh
   exit
   docker container stop my-ubuntu
   docker container rm my-ubuntu
   ```

## Assignment: Working with Different Linux Distributions

In this assignment, you'll explore how different Linux distributions handle package management by installing the same software (FFmpeg) on both **Ubuntu** and **Arch Linux** containers.

- Install FFmpeg on Ubuntu
  - Run this to install FFmpeg in the container `apt-get update && apt-get install -y ffmpeg`
- Install FFmpeg on Archlinux
  - Run this to install FFmpeg in the container `pacman -Syu --noconfirm && pacman -S --noconfirm ffmpeg`

<details>
<summary>Example assignment solution</summary>

### Task 1: Install FFmpeg on Ubuntu

1. Run an Ubuntu container:
   ```sh
   docker container run -it --name ubuntu-FFmpeg ubuntu:latest bash
   ```

2. Update package lists and install FFmpeg:
   ```sh
   apt-get update
   apt-get install -y ffmpeg
   ```

3. Verify the installation and check the version:
   ```sh
   ffmpeg -version
   ```

4. Exit the container:
   ```sh
   exit
   ```

### Task 2: Install FFmpeg on Arch Linux

1. Run an Arch Linux container:
   ```sh
   docker container run -it --name arch-ffmpeg archlinux:latest bash
   ```

2. Update package lists and install FFmpeg:
   ```sh
   pacman -Syu --noconfirm
   pacman -S --noconfirm ffmpeg
   ```

3. Verify the installation and check the version:
   ```sh
   FFmpeg -version
   ```

4. Exit the container:
   ```sh
   exit
   ```

### Task 3: Compare the Differences

1. Check if there are any differences in:
   - Installation process
   - Package management commands
   - Version of FFmpeg available in each distribution
   - Size of the container after installation (use `docker container ls -s`)

2. Clean up both containers:
   ```sh
   docker container rm ubuntu-ffmpeg arch-ffmpeg
   ```
</details>   

### Discussion Points

- What are the differences in the FFmpeg versions and why?
    <details>
    <summary>Answer</summary>
    Arch linux typically has the latest package versions. Ubuntu typically  has more stable versions of packages.
    </details>
- Why might you choose different base images for your applications?
    <details>
    <summary>Answer</summary>
    Base image selection depends on several factors including: 1) Familiarity with the distribution, 2) Specific package or dependency requirements, 3) Security considerations, 4) Image size constraints, and 5) Deployment environment requirements. For example, Alpine Linux offers minimal size but fewer packages, while Ubuntu provides more packages but larger image sizes. Some applications may require specific libraries or versions only available in certain distributions.
    </details>

- What are the trade-offs between using smaller images vs. more fully-featured ones?
    <details>
    <summary>Answer</summary>
    Smaller images (like Alpine) offer faster downloads, reduced storage requirements, and smaller attack surfaces for improved security. However, they often lack development tools, have fewer packages available, and may use alternative libraries (like musl libc instead of glibc) that cause compatibility issues. Fully-featured images (like Ubuntu) provide more packages, better documentation, and familiar environments for developers, but consume more resources and may include unnecessary components that increase security risks.
    </details>

- How might different package managers affect your deployment processes?
    <details>
    <summary>Answer</summary>
    Package managers impact deployment in several ways: 1) Different syntax and commands require separate scripts or configuration for each distribution, 2) Update mechanisms vary in reliability and predictability, 3) Package availability and versioning differences may require custom compilation in some distributions, 4) Cache management varies, affecting build times and layer sizes, and 5) Security update processes differ across distributions. Teams typically standardize on one distribution to avoid these complexities in production environments.
    </details>

## Next Steps

After completing this introductory exercise, you'll be ready to explore the more advanced topics in the other exercises:

- Network namespaces and container networking
- Storage and volumes
- Docker Compose for multi-container applications
- Container orchestration concepts

Remember, containers are isolated but share the host's kernel, which explains the performance and resource efficiency advantages they have over traditional virtual machines.