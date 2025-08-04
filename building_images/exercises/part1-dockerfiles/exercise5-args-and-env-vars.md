# Exercise 5: Working with Arguments and Environment Variables

## Introduction

Docker provides mechanisms for making your images configurable both at build time (using ARG instructions) and run time (using ENV instructions). This exercise covers how to use build arguments and environment variables to create flexible and reusable Docker images.

## Objectives

- Understand the difference between ARG and ENV instructions
- Use build arguments to create configurable images
- Set and use environment variables in containers
- Pass environment variables at container runtime
- Create a configurable application using environment variables

## Prerequisites

- Completed Exercise 4: Multi-stage Builds
- Docker installed on your system

## Instructions

### Step 1: Understanding ARG vs ENV

- **ARG**: Used during image build time. Not available to running containers.
- **ENV**: Sets environment variables in the image. Available during build and in running containers.

### Step 2: Using Build Arguments (ARG)

Let's create a Dockerfile that uses build arguments:

1. Create a new directory:

   ```bash
   mkdir -p ./configurable-app
   cd ./configurable-app
   ```

2. Create a Dockerfile that accepts build arguments:

   ```bash
   cat > Dockerfile << 'EOF'
   # Use build arguments to select base image version
   ARG NODE_VERSION=14
   FROM node:${NODE_VERSION}-alpine

   # Use build arguments to set up the working directory
   ARG APP_DIR=/app
   WORKDIR ${APP_DIR}

   # Copy package files
   COPY package*.json ./

   # Use build arguments to determine dev or prod install
   ARG NODE_ENV=production
   ENV NODE_ENV=${NODE_ENV}
   RUN if [ "$NODE_ENV" = "production" ]; then \
         npm install --production; \
       else \
         npm install; \
       fi

   # Copy the app
   COPY . .

   # Default port, can be overridden at build time
   ARG PORT=3000
   ENV PORT=${PORT}
   EXPOSE ${PORT}

   # Start the app
   CMD ["node", "index.js"]
   EOF
   ```

3. Create a simple Node.js application:

   ```bash
   cat > index.js << 'EOF'
   const express = require('express');
   const app = express();

   // Get port from environment variable
   const port = process.env.PORT || 3000;
   
   // Get message from environment variable or use default
   const message = process.env.MESSAGE || 'Hello from a configurable app!';

   app.get('/', (req, res) => {
     res.send(`${message}<br><br>Environment: ${process.env.NODE_ENV}`);
   });

   app.listen(port, () => {
     console.log(`App running on port ${port}`);
     console.log(`NODE_ENV: ${process.env.NODE_ENV}`);
   });
   EOF
   ```

4. Create a package.json file:

   ```bash
   cat > package.json << 'EOF'
   {
     "name": "configurable-app",
     "version": "1.0.0",
     "description": "A configurable Node.js application",
     "main": "index.js",
     "scripts": {
       "start": "node index.js"
     },
     "dependencies": {
       "express": "^4.17.1"
     },
     "devDependencies": {
       "nodemon": "^2.0.7"
     }
   }
   EOF
   ```

5. Build with default arguments:

   ```bash
   docker build -t config-app:default .
   ```

6. Build with custom arguments:

   ```bash
   docker build \
     --build-arg NODE_VERSION=16 \
     --build-arg NODE_ENV=development \
     --build-arg PORT=8000 \
     -t config-app:dev .
   ```

### Step 3: Working with Environment Variables (ENV)

1. Run a container with the default image:

   ```bash
   docker run -d -p 3000:3000 --name config-default config-app:default
   ```

2. Run a container with custom environment variables:

   ```bash
   docker run -d -p 8000:8000 -e PORT=8000 -e MESSAGE="This message was set at runtime" --name config-custom config-app:dev
   ```

3. Access both containers:

   ```bash
   curl http://localhost:3000
   curl http://localhost:8000
   ```

4. Inspect the containers to see the ENV variables in use

   ```sh
   docker inspect config-app:default | jq '.[0].Config.Env'
   docker inspect config-app:dev | jq '.[0].Config.Env'
   ```

### Step 4: Using Environment Variable Files

1. Create an environment variable file:

   ```bash
   cat > prod.env << 'EOF'
   PORT=5000
   MESSAGE=Production Environment Message
   NODE_ENV=production
   EOF
   ```

2. Run a container using the env file:

   ```bash
   docker run -d -p 5000:5000 \
     --env-file prod.env \
     --name config-env-file config-app:default
   ```

3. Access the container:

   ```bash
   curl http://localhost:5000
   ```

### Step 6: Security Considerations

Some best practices for sensitive information:

1. **Never hardcode secrets** in your Dockerfile - they become part of your image history.

2. Use build arguments for non-sensitive data that varies between builds.

3. For sensitive data, use:
   - Environment variables passed at runtime
   - Docker secrets (in swarm mode)
   - External secret management tools

## Discussion

Consider these points:

- When would you use ARG vs ENV in your Dockerfiles?
- What are the security implications of using environment variables for secrets?
- How can you check what environment variables are set in a running container?
- What's the advantage of using an env file over individual -e flags?

## Answers

### When would you use ARG vs ENV in your Dockerfiles?

- Use **ARG** for build-time configuration that varies between builds but isn't needed at runtime
- Use **ENV** for variables that need to be available during both build and runtime
- ARG values don't persist in the final image, while ENV values do
- Convert important ARG values to ENV if they need to be accessible to the running application

### What are the security implications of using environment variables for secrets?

- Environment variables are visible via `docker inspect` commands
- They can be accidentally logged or exposed in error messages
- They're accessible to any process running in the container
- For sensitive data, prefer Docker secrets, mounted volumes with restricted permissions, or dedicated secret management tools

### How can you check what environment variables are set in a running container?

- Run `docker exec <container_name> env` to see all environment variables
- Use `docker exec <container_name> printenv VARIABLE_NAME` to check a specific variable
- Examine the "Config.Env" section in `docker inspect <container_name>` output
- Look at the process environment inside the container using tools like `ps e`

### What's the advantage of using an env file over individual -e flags?

- Better organization and readability for multiple variables
- Easier to maintain, version control, and document
- Simplifies deployment across different environments (dev, staging, prod)
- Reduces command length and complexity when many variables are needed
- Makes configuration changes more visible in source control

## Next Steps

In the next part, you'll learn about Docker Compose for defining and running multi-container applications.
