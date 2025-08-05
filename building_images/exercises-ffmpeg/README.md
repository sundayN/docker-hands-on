# FFmpeg Docker Exercises

This folder contains hands-on exercises for building and running FFmpeg-powered video processing tools in Docker containers. You will learn how to create both command-line and web-based video processing services using Python, MoviePy, and FFmpeg.

## Contents

- **1-build-processor.md**  
  Learn to build a Docker image that runs a Python script for batch video processing using MoviePy and FFmpeg. The script demonstrates resizing videos, extracting audio, creating GIF previews, and changing playback speed.  
  You will:
  - Build the image with `docker build`
  - Run the processor with input/output volumes
  - Extend the script for more advanced video operations

- **2-web-service-exercise.md**  
  Step-by-step guide to building a web-based video processing service. This exercise walks you through:
  - Creating a Flask web app for uploading and processing videos
  - Building a Docker image for the web service
  - Using Docker Compose for easy deployment
  - Exploring and extending the web interface and API endpoints
  - Configuring the service with environment variables

## Key Learning Outcomes

- How to containerize video processing workflows with FFmpeg and Python
- Using Docker volumes for input and output data management
- Building both CLI and web-based video processing tools
- Configuring and extending containerized services for real-world use

## Getting Started

1. **Batch Processor:**  
   See [1-build-processor.md](./1-build-processor.md) for instructions on building and running the command-line processor.

2. **Web Service:**  
   See [2-web-service-exercise.md](./2-web-service-exercise.md) for building and running the web-based video processing service.

## Why Use Docker for FFmpeg?

- Ensures a consistent, reproducible environment for video processing
- Simplifies dependency management and deployment
- Makes it easy to scale and extend your processing workflows
