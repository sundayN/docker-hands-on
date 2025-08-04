# FFmpeg Docker Example

This example demonstrates how to create a Docker image with FFmpeg installed for video processing tasks.

## What's Included

- A Dockerfile that sets up an Ubuntu-based environment with FFmpeg
- A Python script that uses moviepy (which relies on FFmpeg) to process video files
- Examples of common video operations: resizing, extracting audio, creating GIFs, and changing playback speed

## Building the Image

To build the Docker image:

```bash
docker build -t ffmpeg-processor .
```

## Using the Container

The container expects video files to be mounted to the `/data` volume:

```bash
# Process a video with default output location (default: input location)
docker run -v  ../../docker-cli/volumes/data:/data fmpeg-processor:latest /data/park.ts

# Process a video with custom output location
mkdir -p ./output
docker run -v  ../../docker-cli/volumes/data:/data -v ./output:/output ffmpeg-processor:latest /data/park.ts /output
```

## Video Processing Operations

The container demonstrates several FFmpeg capabilities:

1. **Resize Video**: Scales the video to 640px width while maintaining aspect ratio
2. **Extract Audio**: Pulls out the audio track as an MP3 file
3. **Create GIF**: Generates a short preview GIF from the first few seconds
4. **Speed Up Video**: Creates a version that plays at 2x speed

## Extending the Container

You can modify the `video_processor.py` script to add additional FFmpeg functionality:

- Video format conversion
- Applying filters and effects
- Cutting and merging clips
- Adding watermarks or subtitles

## Why Use Docker for FFmpeg?

- **Consistent Environment**: Ensures FFmpeg and all dependencies are correctly installed
- **Portability**: Works the same way across different operating systems
- **Isolation**: Keeps FFmpeg dependencies separate from your system
- **Reproducibility**: Anyone can rebuild the exact same processing environment

## Advanced Usage

You can customize the Dockerfile to include additional FFmpeg libraries and codecs by modifying the apt-get installation line.
