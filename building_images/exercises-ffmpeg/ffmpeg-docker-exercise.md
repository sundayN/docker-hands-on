# Exercise: Building a Media Processing Container with FFmpeg

## Introduction

FFmpeg is a powerful tool for handling multimedia files and streams. In this exercise, you'll learn how to create a Docker container that uses FFmpeg to process video files. This approach is particularly useful for creating reproducible media processing pipelines and services.

## Objectives

- Create a Docker image with FFmpeg installed
- Build a container that can process video files using FFmpeg
- Use volume mounting to process local files with the container
- Understand how to package multimedia processing tools in Docker

## Prerequisites

- Docker installed on your system
- Basic understanding of multimedia concepts
- Video file(s) for testing

## Instructions

### Step 1: Create a Directory Structure

```bash
mkdir -p ~/ffmpeg-docker/{input,output}
cd ~/ffmpeg-docker
```

### Step 2: Create the Dockerfile

Create a Dockerfile that installs FFmpeg and necessary tools:

```bash
cat > Dockerfile << 'EOF'
FROM ubuntu:22.04

# Avoid prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Install FFmpeg and other required tools
RUN apt-get update && apt-get install -y \
    ffmpeg \
    python3 \
    python3-pip \
    --no-install-recommends \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set up working directory
WORKDIR /app

# Copy the script file
COPY video_processor.py .

# Install Python dependencies
RUN pip3 install --no-cache-dir moviepy

# Create volume mount point for input/output files
VOLUME /data

# Set default command
CMD ["python3", "video_processor.py"]
EOF
```

### Step 3: Create a Processing Script

Create a Python script that uses FFmpeg via the moviepy library:

```bash
cat > video_processor.py << 'EOF'
#!/usr/bin/env python3
"""
Simple video processor using FFmpeg via moviepy.
This script demonstrates common video processing tasks using FFmpeg.
"""

import os
import sys
from moviepy.editor import VideoFileClip

def process_video(input_path, output_folder):
    """Process a video file using FFmpeg through moviepy."""
    try:
        # Create output folder if it doesn't exist
        os.makedirs(output_folder, exist_ok=True)
        
        # Load the video clip
        clip = VideoFileClip(input_path)
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)
        
        # Example 1: Resize video
        resized_clip = clip.resize(width=640)
        resized_clip.write_videofile(
            os.path.join(output_folder, f"{name}_resized{ext}"),
            codec="libx264"
        )
        
        # Example 2: Extract audio
        audio = clip.audio
        if audio:
            audio.write_audiofile(
                os.path.join(output_folder, f"{name}_audio.mp3")
            )
        
        # Example 3: Create a gif
        clip_small = clip.resize(width=320).subclip(0, min(3, clip.duration))
        clip_small.write_gif(
            os.path.join(output_folder, f"{name}_preview.gif"),
            fps=10
        )
        
        # Example 4: Speed up video (2x)
        fast_clip = clip.speedx(2)
        fast_clip.write_videofile(
            os.path.join(output_folder, f"{name}_fast{ext}"),
            codec="libx264"
        )
        
        # Clean up
        clip.close()
        
        print(f"Video processing complete. Files saved to {output_folder}")
        return True
        
    except Exception as e:
        print(f"Error processing video: {e}")
        return False

if __name__ == "__main__":
    # Check if the container is run without arguments
    if len(sys.argv) < 2:
        print("""
FFmpeg Video Processor Container

Usage:
  docker run -v /path/to/videos:/data ffmpeg-processor:latest /data/input.mp4

This will process the input.mp4 file and save outputs to the /data directory.

Examples:
  Basic:   docker run -v /local/videos:/data ffmpeg-processor:latest /data/input.mp4
  Custom:  docker run -v /local/videos:/data -v /local/output:/output ffmpeg-processor:latest /data/input.mp4 /output
        """)
        sys.exit(1)
    
    # Process arguments
    input_file = sys.argv[1]
    output_dir = "/data"  # Default output to /data volume
    
    if len(sys.argv) > 2:
        output_dir = sys.argv[2]
    
    # Process the video
    if process_video(input_file, output_dir):
        sys.exit(0)
    else:
        sys.exit(1)
EOF
```

Make the script executable:

```bash
chmod +x video_processor.py
```

### Step 4: Build the Docker Image

```bash
docker build -t ffmpeg-processor .
```

### Step 5: Prepare Test Files

Place a video file in your input directory. If you don't have one, you can download a sample:

```bash
# Optional: Download a sample video if needed
curl -L "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4" -o input/sample.mp4
```

### Step 6: Process a Video File

Run the container to process your video:

```bash
docker run --rm \
  -v "$(pwd)/input:/data" \
  -v "$(pwd)/output:/output" \
  ffmpeg-processor:latest /data/sample.mp4 /output
```

### Step 7: Create a Direct FFmpeg Example

Let's also create a simpler version that directly uses FFmpeg without Python:

```bash
cat > Dockerfile.ffmpeg << 'EOF'
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Install FFmpeg
RUN apt-get update && apt-get install -y \
    ffmpeg \
    --no-install-recommends \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Volume for input/output files
VOLUME /data

# Default: Show FFmpeg help
ENTRYPOINT ["ffmpeg"]
CMD ["-h"]
EOF
```

Build this image:

```bash
docker build -f Dockerfile.ffmpeg -t ffmpeg-direct .
```

Use it for direct FFmpeg commands:

```bash
# Example: Convert a video to MP4
docker run --rm \
  -v "$(pwd)/input:/input" \
  -v "$(pwd)/output:/output" \
  ffmpeg-direct -i /input/sample.mp4 -c:v libx264 -crf 23 -preset medium -c:a aac -b:a 128k /output/converted.mp4

# Example: Extract frames as images
docker run --rm \
  -v "$(pwd)/input:/input" \
  -v "$(pwd)/output:/output" \
  ffmpeg-direct -i /input/sample.mp4 -vf "fps=1" /output/frame-%03d.jpg
```

### Step 8: Create a Docker Compose File

Create a docker-compose.yml file to simplify the process:

```bash
cat > docker-compose.yml << 'EOF'
version: '3'

services:
  ffmpeg-processor:
    build:
      context: .
    volumes:
      - ./input:/data
      - ./output:/output
    command: /data/sample.mp4 /output
    
  ffmpeg-direct:
    build:
      context: .
      dockerfile: Dockerfile.ffmpeg
    volumes:
      - ./input:/input
      - ./output:/output
    # Set command based on what you want to process
    # Uncomment and modify as needed:
    # command: -i /input/sample.mp4 -c:v libx264 -crf 23 -preset medium -c:a aac -b:a 128k /output/converted.mp4
EOF
```

Run with Docker Compose:

```bash
# Run the processor service
docker compose up ffmpeg-processor

# For direct FFmpeg operations, edit the command in docker-compose.yml first
# docker compose up ffmpeg-direct
```

## Discussion Points

- Why might containerizing FFmpeg be useful in production environments?
- What are the advantages of using a wrapper script (like our Python script) versus direct FFmpeg commands?
- How would you extend this container to handle multiple files or watch a directory for new files?
- What other FFmpeg operations would be useful to include in this container?

## Advanced Challenges

1. Modify the container to create a simple web service that accepts video uploads and processes them.
2. Create a multi-stage build to reduce the final image size.
3. Add more advanced FFmpeg operations like:
   - Adding watermarks to videos
   - Creating timelapse videos from image sequences
   - Splitting a video into multiple segments
   - Creating a mosaic of multiple input videos

## Cleanup

When you're finished with the exercise:

```bash
docker compose down
docker rmi ffmpeg-processor ffmpeg-direct
```
