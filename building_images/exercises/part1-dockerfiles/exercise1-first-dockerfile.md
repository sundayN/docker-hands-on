# Exercise 1: Creating Your First Dockerfile

## Introduction

A Dockerfile is a text document that contains all the commands a user could call on the command line to assemble an image. This exercise introduces you to the basic structure and syntax of a Dockerfile.

## Objectives

- Understand the basic structure of a Dockerfile
- Learn common Dockerfile instructions
- Create and validate a simple Dockerfile

## Prerequisites

- Docker installed on your system
- Basic understanding of command-line operations

## Instructions

### Step 1: Explore Dockerfile Syntax

A Dockerfile typically includes the following key instructions:

- `FROM`: Specifies the base image
- `WORKDIR`: Sets the working directory inside the container
- `COPY`: Copies files from host to container
- `RUN`: Executes commands during build
- `CMD`: Defines the default command to run when the container starts
- `EXPOSE`: Documents which ports the container listens on

### Step 2: Create a Simple Node.js Dockerfile

```bash
# Clone the docker-hands-on Repo
git clone https://github.com/BME-TI-Engineering/docker-hands-on.git
```

Navigate to the `dockerfile/simple-nodejs` directory and examine the files in VScode

You'll find:

- `app.js`: A simple Node.js web application
- `package.json`: Node.js dependencies
- `Dockerfile`: Instructions to build the image

Let's look at the Dockerfile:

```dockerfile
# A docker base image based on Node.js 8
FROM node:8

# Set app working directory
WORKDIR /usr/src/app

# Install app dependencies
# Copy package.json AND package-lock.json and then run npm install
COPY package*.json ./
RUN npm install

# Copy the node.js app to the working directory
COPY app.js ./

RUN echo "This runs during the build process..." 

# Set the default execution command for this container
CMD node app.js
```

### Step 3: Understanding Each Instruction

Let's break down what each line does:

1. `FROM node:8`: Starts with an official Node.js image as the base
2. `WORKDIR /usr/src/app`: Creates and sets the working directory inside the container
3. `COPY package*.json ./`: Copies the package.json file to optimize build caching
4. `RUN npm install`: Installs dependencies
5. `COPY app.js ./`: Copies the application code
6. `RUN echo "..."`: Demonstrates a command that executes during build time
7. `CMD node app.js`: Specifies what command to run when the container starts

### Step 4: Create Your Own Dockerfile

Now, let's create your own Dockerfile for a simple HTML page:

1. Create a new directory:

   ```bash
   mkdir -p ~/my-first-docker
   cd ~/my-first-docker
   ```

2. Create a simple HTML file named `index.html`:

   ```bash
   echo '<html><body><h1>My First Docker Image</h1><p>This page is served from a custom Docker image</p></body></html>' > index.html
   ```

3. Create a Dockerfile:

   ```bash
   touch Dockerfile
   ```

4. Add the following content to the Dockerfile:

   ```dockerfile
   # Use nginx as the base image
   FROM nginx:alpine

   # Copy the HTML file to the nginx serve directory
   COPY index.html /usr/share/nginx/html/

   # Expose port 80
   EXPOSE 80

   # The default command is inherited from the base image
   ```

### Step 5: Validate Your Dockerfile

Check that your Dockerfile is correct by using the linter:

```bash
docker run --rm -i hadolint/hadolint < Dockerfile
```

## Discussion

Docker Image Layers and Build Process

Docker images are built using a layered architecture where each instruction in the Dockerfile creates a new layer. These layers are cached and reused during subsequent builds, which can significantly improve build performance.

Key concepts:

- Each layer is immutable and represents a diff of the file system changes
- Layers are stacked on top of each other to form the final image
- Only modified layers need to be rebuilt, saving time and resources
- The order of commands matters: frequently changing items should come later

Best practices:

- Group related commands using RUN with && to reduce layer count
- Use .dockerignore to exclude unnecessary files
- Place infrequently changing commands (like dependency installation) early
- Place frequently changing commands (like source code copying) later

For more information on image layering and build optimization, refer to the official Docker documentation:
https://docs.docker.com/build/guide/layers/

## Questions

- Why do we copy `package.json` before copying the application code? HINT: Layers
- What is the difference between `RUN` and `CMD` instructions? HINT: image vs container
- Why is it important to use specific versions in the `FROM` instruction instead of just `node:latest`? HINT: compatibility

## Next Steps

In the next exercise, you will build and tag the Docker image you just defined.
