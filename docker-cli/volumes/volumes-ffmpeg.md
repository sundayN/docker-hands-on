
# Docker Volumes: Hands-on Lab

## Introduction

Docker volumes provide persistent storage for containers, addressing the ephemeral nature of container storage. When containers are removed, their internal data is typically lost. Volumes solve this problem by allowing you to persist data outside the container lifecycle. This lab explores how Docker implements different volume types and how to manage persistent data across containers.

## Lab Objectives

By the end of this lab, you will:

- Understand the different storage options in Docker (volumes, bind mounts, tmpfs)
- Learn how to create and manage Docker volumes
- Share data between containers using volumes
- Implement data persistence across container restarts and removals
- Use volume drivers for specialized storage needs
- Apply best practices for managing container data

## Part 1: Understanding Docker Storage Options

Docker offers three main storage options:

### 1.1 Docker Volumes

Docker-managed volumes stored in `/var/lib/docker/volumes/` on the host:

```sh
# Create a named volume
docker volume create my-data

# List all volumes
docker volume ls

# Inspect a volume
docker volume inspect my-data
```

### 1.2 Bind Mounts

Link a container directory to any location on the host filesystem:

```sh
# Mount a host directory to a container
mkdir ~/host-data
echo "Host data file" > ~/host-data/test.txt
docker run -it --mount type=bind,source=~/host-data,target=/app-data alpine sh
```

> Abbreviated version
> ```sh
> docker run -it -v ~/host-data:/app-data alpine sh
> ```

Inspect the contents of the app-data folder

### 1.3 tmpfs Mounts

Store data in the host's memory only:

```sh
# Create a container with a tmpfs mount
docker run -it --mount type=tmpfs,destination=/app-temp alpine sh
```

## Part 2: Working with Docker Volumes

### 2.1 Using Volumes to Process Video Files

Suppose you have a video file `city.ts` in your project’s `data` directory. Let’s use Docker volumes to process this file with FFmpeg inside a container.

#### Step 1: Prepare the Data Directory

```sh
# Ensure you have a data directory with city.ts in your project root
ls data/city.ts
```

#### Step 2: Run FFmpeg in a Container with a Bind Mount

```sh
# Convert the transport stream to MP4 using a bind mount
docker run --rm \
  -v $(pwd)/data:/data \
  jrottenberg/ffmpeg:4.4-alpine \
  -i /data/city.ts -c:v libx264 -c:a aac /data/output.mp4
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

This section is inspired by the [FFmpeg Reference guide](https://docs.google.com/presentation/d/1QqPRYrF_hcAsrxrspzYu2YYk3oMSbSdRGcriWRpkp6M/edit?slide=id.p#slide=id.p), a [markdown version of the guide](./data/FFMPEG-ReferenceGuide.md) is included here for convinience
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
> `jrottenberg/ffmpeg:4.4-alpine` does not have the libvmaf filter so we use a different ffmpeg container `linuxserver/ffmpeg`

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

View the VMAF score in the saved filr

```sh
cat data/city-vmaf.xml
```

Repeat step 3 with a diffeent `crf` value to see the change in VMAF score.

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


---

These updated exercises will give your students practical, media-focused experience with Docker volumes and FFmpeg, making the learning process both relevant and engaging!