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
