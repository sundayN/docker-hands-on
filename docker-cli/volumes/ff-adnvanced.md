# Multi-Container Media Processing Workflow

## Exercise: Multi-Container Media Workflow

This exercise simulates a professional media processing pipeline using multiple containers and shared volumes.

#### Step 1: Create Workflow Volumes

```sh
# Create volumes for different stages of the workflow
docker volume create ingest
docker volume create transcoded
docker volume create delivery
```

#### Step 2: Copy Source Files to Ingest Volume

```sh
# Copy our sample to the ingest volume
docker run --rm \
  -v $(pwd)/data:/source \
  -v ingest:/destination \
  alpine sh -c "cp /source/sample.ts /destination/"
```

#### Step 3: Create a Processing Container for Transcoding

```sh
# Transcode to ProRes for editing (mimicking professional workflow)
docker run --rm \
  -v ingest:/input \
  -v transcoded:/output \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /input/sample.ts \
  -c:v prores_ks -profile:v 3 \
  -c:a pcm_s24le \
  /output/sample_edit_master.mov
```

#### Step 4: Create a Delivery Container for Multiple Output Formats

```sh
# Generate HD MP4 for streaming
docker run --rm \
  -v transcoded:/master \
  -v delivery:/output \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /master/sample_edit_master.mov \
  -c:v libx264 -preset slow -crf 22 \
  -c:a aac -b:a 192k \
  /output/sample_hd.mp4

# Generate SD MP4 for mobile
docker run --rm \
  -v transcoded:/master \
  -v delivery:/output \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /master/sample_edit_master.mov \
  -vf scale=854:480 \
  -c:v libx264 -preset slow -crf 23 \
  -c:a aac -b:a 128k \
  /output/sample_sd.mp4

# Extract audio
docker run --rm \
  -v transcoded:/master \
  -v delivery:/output \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /master/sample_edit_master.mov \
  -vn -c:a aac -b:a 192k \
  /output/sample_audio.aac
```

### 4. Improved Challenge Solution

## Challenge Solution: Complete Media Processing Pipeline

Here's an example solution for the challenge:

```sh
#!/bin/bash
# save this as process-media.sh

# Create processing volume if it doesn't exist
docker volume create media-processing

# Step 1: Copy source files to volume
docker run --rm \
  -v $(pwd)/data:/source \
  -v media-processing:/destination \
  alpine sh -c "cp /source/*.ts /destination/ 2>/dev/null || echo 'No .ts files found'"

# Step 2: Process all .ts files
docker run --rm \
  -v media-processing:/media \
  jrottenberg/ffmpeg:4.4-alpine sh -c '
    # Convert all .ts files to mp4
    for f in /media/*.ts; do
      if [ -f "$f" ]; then
        echo "Converting $f to MP4..."
        base=$(basename "$f" .ts)
        ffmpeg -i "$f" -c:v libx264 -preset medium -crf 22 -c:a aac -b:a 128k "/media/${base}.mp4"
      fi
    done
    
    # Extract thumbnails
    for f in /media/*.mp4; do
      if [ -f "$f" ]; then
        echo "Extracting thumbnail from $f..."
        base=$(basename "$f" .mp4)
        ffmpeg -i "$f" -ss 00:00:05 -vframes 1 "/media/${base}_thumb.jpg"
      fi
    done
    
    # Extract audio
    for f in /media/*.mp4; do
      if [ -f "$f" ]; then
        echo "Extracting audio from $f..."
        base=$(basename "$f" .mp4)
        ffmpeg -i "$f" -vn -c:a aac -b:a 192k "/media/${base}_audio.aac"
      fi
    done
    
    # Optional: Clean up intermediate files
    # rm /media/*.ts
  '

# Step 3: Copy results back to local data directory
docker run --rm \
  -v media-processing:/source \
  -v $(pwd)/data:/destination \
  alpine sh -c "cp /source/*.mp4 /source/*.jpg /source/*.aac /destination/"

echo "Processing complete! Results saved to data directory."
```

Make it executable and run:

```sh
chmod +x process-media.sh
./process-media.sh
```

This script demonstrates how Docker volumes enable complex media workflows with clean separation of storage and processing.
