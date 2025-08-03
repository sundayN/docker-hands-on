## Enhanced FFmpeg Volume Exercises

This section is inspired by the [FFmpeg Reference guide](https://docs.google.com/presentation/d/1QqPRYrF_hcAsrxrspzYu2YYk3oMSbSdRGcriWRpkp6M/edit?slide=id.p#slide=id.p), a [markdown version of the guide](./data/FFMPEG-ReferenceGuide.md) is included here for convinience

### Exercise: Advanced Video Processing with Volumes

This exercise demonstrates how Docker volumes enable complex media workflows using FFmpeg's advanced features.

#### Step 1: Create a Processing Volume

```sh
# Create a named volume for processing large media files
docker volume create media-processing
```

#### Step 2: Scale and Convert Frame Rate

Using techniques from the reference guide, let's scale our video and perform frame rate conversion:

```sh
# Using ffmpeg to get frame rate (works in all versions)
docker run --rm \
  -v $(pwd)/data:/data \
  jrottenberg/ffmpeg:4.4-alpine \
  ffmpeg -i /data/city.ts 2>&1 | grep -o '[0-9]\+\.[0-9]\+ fps' | head -1
```

```sh
# Scale the video to 480p and convert frame rate
docker run --rm \
  -v $(pwd)/data:/input \
  -v media-processing:/output \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /input/city.ts \
  -vf "scale=852:480,minterpolate=fps=30:mi_mode=mci" \
  -c:v libx264 -preset slow -crf 22 \
  -c:a aac -b:a 128k \
  /output/city_480p30.mp4
```

#### Step 3: Analyze Video Quality with VMAF

VMAF (Video Multi-Method Assessment Fusion) helps evaluate video quality:

First, create a lower quality version for comparison

```sh
docker run --rm \
  -v $(pwd)/data:/input \
  -v media-processing:/media \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /input/city.ts \
  -c:v libx264 -crf 28 \
  /media/city_crf28.ts
```

Run VMAF comparison.

> NOTE
> `jrottenberg/ffmpeg:4.4-alpine` does not have the libvmaf filter so we use a differetn ffmpeg container `linuxserver/ffmpeg`

```sh
docker run --rm \
  -v $(pwd)/data:/input \
  -v media-processing:/media \
  linuxserver/ffmpeg \
  -i /input/city.ts \
  -i /media/city_crf28.ts \
  -lavfi "[0:v]setpts=PTS-STARTPTS[reference]; \
          [1:v]setpts=PTS-STARTPTS[distorted]; \
          [distorted][reference]libvmaf=log_fmt=xml:log_path=/input/city-vmaf.xml" \
  -f null -
```

#### Step 4: Inspect the Contents of the Media Processing Volume

After running the previous commands, you can inspect what files have been created in the media-processing volume:

```sh
docker run --rm \
    -v media-processing:/media \
    alpine sh -c "ls -la /media"
```

This command mounts the media-processing volume to a lightweight Alpine container and uses the `ls -la` command to display all files with their details, including permissions, size, and modification date.

You can also view file details or examine specific files:

```sh
# Get file details
docker run --rm \
    -v media-processing:/media \
    alpine sh -c "find /media -type f -exec du -h {} \; | sort -hr"
```

```sh
# View the first few seconds of a video file's metadata
docker run --rm \
    -v media-processing:/media \
    jrottenberg/ffmpeg:4.4-alpine \
    -i /media/city_480p30.mp4 -hide_banner -t 0
```


### 3. Add a Multi-Container Media Processing Workflow

### Exercise: Multi-Container Media Workflow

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
# Generate multiple delivery formats
docker run --rm \
  -v transcoded:/master \
  -v delivery:/output \
  jrottenberg/ffmpeg:4.4-alpine sh -c '
    # HD MP4 for streaming
    ffmpeg -i /master/sample_edit_master.mov -c:v libx264 -preset slow -crf 22 -c:a aac -b:a 192k /output/sample_hd.mp4
    
    # SD MP4 for mobile
    ffmpeg -i /master/sample_edit_master.mov -vf scale=854:480 -c:v libx264 -preset slow -crf 23 -c:a aac -b:a 128k /output/sample_sd.mp4
    
    # Extract audio
    ffmpeg -i /master/sample_edit_master.mov -vn -c:a aac -b:a 192k /output/sample_audio.aac
  '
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
