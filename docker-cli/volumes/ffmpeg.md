## Part 2: Working with Docker Volumes (FFmpeg Edition)

### 2.1 Using Volumes to Process Video Files

Suppose you have a video file `sample.ts` in your project’s `data` directory. Let’s use Docker volumes to process this file with FFmpeg inside a container.

#### Step 1: Prepare the Data Directory

```sh
# Ensure you have a data directory with sample.ts in your project root
ls data/sample.ts
```

#### Step 2: Run FFmpeg in a Container with a Bind Mount

```sh
# Convert the transport stream to MP4 using a bind mount
docker run --rm \
  -v $(pwd)/data:/data \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /data/sample.ts -c:v libx264 -c:a aac /data/output.mp4
```

- This command mounts your local `data` folder into the container and writes the output file back to the same folder.

#### Step 3: Inspect the Output

```sh
ls data/output.mp4
```

- You should see `output.mp4` created by FFmpeg inside the container.

---

### Exercise: Batch Video Processing with Volumes

Let’s process multiple files and extract thumbnails using Docker volumes and FFmpeg.

#### Step 1: Batch Convert All `.ts` Files to `.mp4`

```sh
# Place several .ts files in the data directory
ls data/*.ts

# Batch convert using a shell loop (on your host)
for f in data/*.ts; do
  docker run --rm -v $(pwd)/data:/data jrottenberg/ffmpeg:4.4-alpine \
    -i /data/$(basename "$f") -c:v libx264 -c:a aac /data/$(basename "${f%.ts}.mp4")
done
```

#### Step 2: Extract Thumbnails from Each Video

```sh
# Extract a thumbnail at 5 seconds from each .mp4 file
for f in data/*.mp4; do
  docker run --rm -v $(pwd)/data:/data jrottenberg/ffmpeg:4.4-alpine \
    -i /data/$(basename "$f") -ss 00:00:05 -vframes 1 /data/$(basename "${f%.mp4}.jpg")
done
```

---

### Exercise: Advanced Video Processing with Volumes

This exercise demonstrates how Docker volumes enable complex media workflows using FFmpeg's advanced features.

#### Step 1: Create a Processing Volume

```sh
# Create a named volume for processing large media files
docker volume create media-processing
```

---

These updated exercises will give your students practical, media-focused experience with Docker volumes and FFmpeg, making the learning process both relevant and engaging!