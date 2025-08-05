# Building a Web-Based FFmpeg Processing Service

## Introduction

In this exercise, you'll learn how to create a Docker container that runs a web service for processing video files using FFmpeg. This approach allows users to upload videos through a web interface and process them without needing to install FFmpeg or understand command-line operations.

## Objectives

- Create a Docker image that combines FFmpeg with a web server
- Build a simple web interface for video processing
- Configure volume mapping for persistent storage of processed videos
- Use environment variables to configure the container behavior
- Understand the architecture of a containerized web service

## Prerequisites

- Docker installed on your system
- Basic understanding of web applications
- Completed the basic FFmpeg container exercise

## Instructions

### Step 1: Examine the Web Application Structure

The web application consists of:

- A Flask-based Python web server
- HTML/CSS/JavaScript for the frontend
- Integration with FFmpeg for video processing
- API endpoints for file upload and retrieval

Let's look at the key components:

1. **Dockerfile.web**: The container definition for our web service
2. **web_app/server.py**: The Flask application that handles HTTP requests
3. **web_app/templates/index.html**: The frontend interface
4. **requirements-web.txt**: Python dependencies for the web service

### Step 2: Build the Web Service Container

Build the container

```bash
docker build -t ffmpeg-web-service -f Dockerfile.web .
```

### Step 3: Run the Web Service

Create directories for the container volumes

```bash
mkdir -p input output
```

Run the container

```sh
docker run -p 8080:8080 \
  -v "$(pwd)/input:/data" \
  -v "$(pwd)/output:/output" \
  ffmpeg-web-service
```

### Step 4: Use Docker Compose for Easier Deployment

Docker Compose makes it easier to start and configure the service:

Start the web service

```bash
docker compose up ffmpeg-web
```

### Step 5: Explore the Web Interface

1. Open your browser and navigate to: `http://localhost:8080`
2. Upload a video file using the interface
3. Wait for processing to complete
4. Download the processed files

### Step 6: Understanding the Code

Let's examine some key parts of the implementation:

#### The Dockerfile.web

```dockerfile
FROM ubuntu:22.04

# Avoid prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Install FFmpeg, Python, and web server dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    python3 \
    python3-pip \
    --no-install-recommends \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set up working directory
WORKDIR /app

# Install Python dependencies
COPY requirements-web.txt .
RUN pip3 install --no-cache-dir -r requirements-web.txt

# Copy application files
COPY web_app/ ./web_app/
COPY video_processor.py .

# Create volume mount points for input/output files
VOLUME ["/data", "/output"]

# Set default environment variables
ENV PORT=8080 \
    MAX_FILE_SIZE=500MB \
    ALLOWED_FORMATS=mp4,mov,avi,mkv,ts \
    OUTPUT_DIR=/output \
    INPUT_DIR=/data \
    LOG_LEVEL=info

# Expose the web server port
EXPOSE ${PORT}

# Set the entrypoint to the web application
CMD ["python3", "-m", "web_app.server"]
```

#### Key API Endpoints

The server provides several API endpoints:

- `GET /`: The main web interface
- `POST /upload`: Upload and process a video
- `GET /jobs/<job_id>/files/<filename>`: Download a processed file
- `GET /jobs`: List all processing jobs
- `GET /status`: Check if the service is running

### Step 7: Configuring the Service

The service can be configured using environment variables:

```bash
docker run -p 8080:8080 \
  -v "$(pwd)/input:/data" \
  -v "$(pwd)/output:/output" \
  -e PORT=9000 \
  -e MAX_FILE_SIZE=1000MB \
  -e ALLOWED_FORMATS=mp4,mov,avi,mkv,ts,webm \
  -e LOG_LEVEL=debug \
  ffmpeg-web-service
```

### Step 8: Extending the Service

Ideas for extending the service:

1. Add authentication to protect the API
2. Implement job queuing for processing multiple videos
3. Add more video processing options (like adding watermarks, trimming videos)
4. Create a progress indicator for long-running processes
5. Add WebSocket support for real-time processing updates

## Discussion Points

- How does containerizing a web application differ from containerizing a command-line tool?
- What are the security implications of running a web service in a container?
- How would you scale this service if many users were uploading videos simultaneously?
- What's the advantage of separating the web interface from the video processing logic?

## Advanced Challenges

1. Implement secure file uploads with size limits and type validation
2. Add a user authentication system
3. Create a webhook system to notify an external service when processing is complete
4. Implement video streaming for processed videos
5. Use Redis or another message queue for handling long-running processing tasks

## Cleanup

When you're finished with the exercise:

```bash
docker compose down
docker rmi ffmpeg-web-service
```
