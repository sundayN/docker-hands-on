# Exercise 3: Optimizing Docker Images

## Introduction

Optimizing Docker images is crucial for production environments. Smaller images download faster, use less storage, and generally have a smaller attack surface. This exercise teaches best practices for creating efficient Docker images.

## Objectives

- Understand Docker image layering
- Implement best practices to reduce image size
- Use `.dockerignore` to exclude unnecessary files
- Order Dockerfile instructions for better caching

## Prerequisites

- Completed Exercise 2: Building and Tagging Images
- Docker installed on your system

## Instructions

### Step 1: Understanding Docker Image Layers

Each instruction in a Dockerfile creates a layer in the image. When you change a layer, all downstream layers must be rebuilt. This is important to understand for optimization.

View the layers in the Node.js image we built earlier:

```bash
docker image history my-nodejs-app:1.0
```

### Step 2: Using Official and Lightweight Base Images

Let's modify our Node.js Dockerfile to use a more lightweight base image:

1. Navigate to the Node.js app directory:
   ```bash
   cd /Users/sunday.nyamweno/repos/docker-hands-on/building_images/dockerfile/simple-nodejs
   ```

2. Create a new optimized Dockerfile:
   ```bash
   touch Dockerfile.optimized
   ```

3. Add this content:
   ```dockerfile
   # Use a more specific and lightweight base image
   FROM node:14-alpine

   # Set app working directory
   WORKDIR /usr/src/app

   # Install app dependencies
   COPY package*.json ./
   RUN npm install --production

   # Copy the node.js app to the working directory
   COPY app.js ./

   # Set the default execution command for this container
   CMD ["node", "app.js"]
   ```

4. Build the optimized image:
   ```bash
   docker build -f Dockerfile.optimized -t my-nodejs-app:optimized .
   ```

5. Compare the sizes:
   ```bash
   docker image ls my-nodejs-app
   ```

You should see a significant size reduction in the optimized image.

### Step 3: Creating and Using .dockerignore Files

The `.dockerignore` file allows you to exclude files and directories from the build context.

1. Create a `.dockerignore` file:
   ```bash
   touch .dockerignore
   ```

2. Add files and directories to ignore:
   ```
   node_modules
   npm-debug.log
   .git
   .gitignore
   README.md
   .env
   ```

3. Build the image again:
   ```bash
   docker build -f Dockerfile.optimized -t my-nodejs-app:optimized-v2 .
   ```

This prevents unnecessary files from being included in the build context, making builds faster and more secure.

### Step 4: Combining RUN Instructions

Each `RUN` instruction creates a new layer. Combining related commands reduces the number of layers.

Let's optimize the Python Dockerfile:

1. Navigate to the Python directory:
   ```bash
   cd /Users/sunday.nyamweno/repos/docker-hands-on/building_images/dockerfile/simple-python3
   ```

2. Create an optimized Dockerfile:
   ```bash
   touch Dockerfile.optimized
   ```

3. Add this content:
   ```dockerfile
   # Use a lightweight Python image
   FROM python:3.9-slim

   # Set app working directory and install dependencies in one layer
   WORKDIR /app
   
   # Combine RUN commands to reduce layers
   RUN pip install --no-cache-dir tornado && \
       apt-get update && \
       apt-get install -y --no-install-recommends curl && \
       apt-get clean && \
       rm -rf /var/lib/apt/lists/*

   # Copy the webserver python app to the working directory
   COPY simple-web-server.py ./

   # Set the default execution command for this container
   CMD ["python", "./simple-web-server.py"]
   ```

4. Build the optimized image:
   ```bash
   docker build -f Dockerfile.optimized -t my-python-app:optimized .
   ```

5. Compare image sizes:
   ```bash
   docker image ls my-python-app
   ```

### Step 5: Order Instructions for Cache Efficiency

Order matters in Dockerfiles. Instructions that change frequently should come later in the file.

1. In the current Dockerfiles, we've already implemented this best practice by:
   - Copying dependency definitions first (`package.json`)
   - Installing dependencies
   - Copying application code (which changes more frequently)

2. This ensures that if only your application code changes, the dependency installation layers are reused from the cache.

### Step 6: Use Specific Versions

Always use specific versions of base images to ensure reproducible builds:

```dockerfile
# Good - specific version
FROM node:14.17.0-alpine3.13

# Avoid - may change over time
FROM node:latest
```

### Step 7: Run the Optimized Images

Run your optimized applications:

```bash
docker run -d -p 8201:8200 --name nodejs-optimized my-nodejs-app:optimized
docker run -d -p 8001:8000 --name python-optimized my-python-app:optimized
```

## Discussion

Consider these points:
- What is the trade-off between image size and included functionality?
- How does layer caching affect build times during development?
- Why is it important to use specific versions of base images?
- In what scenarios might you choose a full OS base image over a minimal one?

## Next Steps

In the next exercise, you will learn about multi-stage builds, which are especially useful for compiled applications.
