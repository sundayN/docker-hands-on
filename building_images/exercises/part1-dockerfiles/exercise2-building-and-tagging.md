# Exercise 2: Building and Tagging Images

## Introduction

Once you've created a Dockerfile, the next step is to build an image from it. This exercise will teach you how to use the `docker build` command to create images and how to tag them for better organization.

## Objectives

- Build Docker images from a Dockerfile
- Apply tags to images for version control
- Understand the Docker build context
- List and identify images on your system

## Prerequisites

- Completed Exercise 1: Creating Your First Dockerfile
- Docker installed on your system

## Instructions

### Step 1: Basic Docker Build Command

The basic syntax for building a Docker image is:

```bash
docker build -t name:tag /path/to/dockerfile/directory
```

Where:
- `-t name:tag` specifies the name and optional tag for the image
- `/path/to/dockerfile/directory` is the build context (the directory where Docker looks for the Dockerfile and any files referenced in it)

### Step 2: Build the Node.js Application Image

Navigate to the Node.js application directory:

```bash
cd /Users/sunday.nyamweno/repos/docker-hands-on/building_images/dockerfile/simple-nodejs
```

Build the image:

```bash
docker build -t my-nodejs-app:1.0 .
```

This command:
1. Looks for a file named `Dockerfile` in the current directory (`.`)
2. Builds an image following the instructions in the Dockerfile
3. Tags the image as `my-nodejs-app` with version `1.0`

### Step 3: List Available Images

To see all images on your system:

```bash
docker image ls
```

Look for your newly built image in the list:

```
REPOSITORY         TAG       IMAGE ID       CREATED          SIZE
my-nodejs-app      1.0       abc123def456   2 minutes ago    907MB
```

### Step 4: Build the Python Web Server Image

Now let's build the Python web server image:

```bash
cd /Users/sunday.nyamweno/repos/docker-hands-on/building_images/dockerfile/simple-python3
docker build -t my-python-app:1.0 .
```

### Step 5: Understanding Tags

Tags help you identify different versions of the same image. Let's add another tag to our Node.js image:

```bash
docker tag my-nodejs-app:1.0 my-nodejs-app:latest
```

This creates a new tag (`latest`) pointing to the same image.

List your images again to see both tags:

```bash
docker image ls
```

### Step 6: Build with Different Tags

You can also specify tags directly during the build process:

```bash
docker build -t my-python-app:1.0 -t my-python-app:latest .
```

### Step 7: Build with a Different Dockerfile Name

If your Dockerfile has a different name, you can specify it with the `-f` flag:

```bash
# First, let's create a copy of our Dockerfile with a different name
cp Dockerfile Dockerfile.dev

# Then build using that specific file
docker build -f Dockerfile.dev -t my-python-app:dev .
```

### Step 8: View Image History

To understand how an image was built and what layers it contains:

```bash
docker image history my-nodejs-app:1.0
```

This shows each layer in the image and the commands that created them.

### Step 9: Run Your Custom Images

Run the Node.js application:

```bash
docker run -d -p 8200:8200 --name nodejs-container my-nodejs-app:1.0
```

Run the Python application:

```bash
docker run -d -p 8000:8000 --name python-container my-python-app:1.0
```

Access your applications:
- Node.js app: http://localhost:8200
- Python app: http://localhost:8000

### Step 10: Clean Up

Stop and remove the containers:

```bash
docker container stop nodejs-container python-container
docker container rm nodejs-container python-container
```

## Discussion

Consider these points:
- Why is it important to tag your images?
- What happens if you don't specify a tag when building or pulling an image?
- How does Docker's layer caching mechanism speed up builds?
- What is the build context, and why is it important to keep it clean?

## Next Steps

In the next exercise, you will learn how to optimize your Docker images to make them smaller and more efficient.
