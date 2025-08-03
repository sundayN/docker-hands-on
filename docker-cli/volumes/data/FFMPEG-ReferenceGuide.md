# FFMPEG Reference Guide

*By Pierre Hugues Routhier (pierre.hugues.routhier@radio-canada.ca)*

## What is FFMPEG?

FFmpeg is a universal media converter. It can read a wide variety of inputs - including live grabbing/recording devices - apply A/V filters, and transcode the results into a plethora of output formats, including streaming options.

## Installing FFMPEG - The Fully Loaded Version

### Windows:
Visit https://ffmpeg.org/download.html and use the gyan full version to access all libraries

### Mac:
1. Get Homebrew (a Mac-based package manager) by running this in terminal:
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
2. Install FFMPEG and its dependencies:
   ```bash
   brew install ffmpeg
   ```

## FFMPEG as a Transcoder

### Basic FFMPEG Command Line - Transcoding
```bash
ffmpeg -i 2997.mov 2997.mp4
```
> Note: For Windows PowerShell, use `.\ffmpeg`

### Advanced FFMPEG Command Line - Transcoding
```bash
ffmpeg -i 2997.mov -map 1:v -map 0:a -c:v v210 -c:a copy OUTPUT.mov
```

**Command Breakdown:**
- `-map 1:v` - Select video stream from file 1 (source)
- `-map 0:a` - Select audio stream from file 0 (source)
- `-c:v v210` - Video codec specification
- `-c:a copy` - Copy audio stream (no transcoding)

### Frequently Used Video Codecs

| Codec | Description |
|-------|-------------|
| libx264 | H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 |
| libx264rgb | libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 RGB |
| libx265 | H.265 / HEVC |
| prores_ks | Apple ProRes (Profiles: 0=Proxy, 1=LT, 2=Standard, 3=HQ) |
| v210 | Uncompressed yuv 4:2:2 10-bit |

> For a full list of audio and video codecs, type `ffmpeg -encoders`

## FFMPEG as a Video Processor

### Video Processing Use Cases
- Scaling
- Frame Rate Conversion
- Interlacing
- De-interlacing

### Scaling a Video to a Specific Size
```bash
ffmpeg -i 2997.mov -vf scale=3840:2160 2160p2997.mov
```

**With Additional Options:**
```bash
ffmpeg -i 2997.mov -vf scale=3840:2160 -c:v prores_ks -profile:v 3 -vtag apch -f mov -c:a pcm_s16le 2160p2997.mov
```

### Converting Frame Rates with Motion Compensation
```bash
ffmpeg -i Source1080p50.mov \
-vf minterpolate=fps=59.94:mi_mode=tss:me_mode=bidir:me=epzs:mb_size=4:search_param=4 \
-c:v prores_ks \
-profile:v 3 \
-vtag apch \
-f mov \
-c:a pcm_s16le \
Destination1080p5994.mov
```

**Command Breakdown:**
- `minterpolate` - Motion-based frame interpolation
- `fps=59.94` - Destination frame rate
- `mi_mode=tss` - Motion interpolation mode (motion compensation)
- `me_mode=bidir` - Bidirectional motion estimation
- `me=epzs` - Enhanced predictive zonal search algorithm
- `mb_size=4` - Macroblock size
- `search_param=4` - Search parameter

### Interlacing a 1080p Source to an Apple ProRes 1080i File
```bash
ffmpeg -i 1080p_source.mov \
-vf interlace=lowpass=linear \
-flags +ildct+ilme \
-c:v prores_ks \
-profile:v 3 \
-vtag apch \
-f mov \
-c:a pcm_s24le \
1080i_destination_ProRes.mov
```

**Command Breakdown:**
- `interlace=lowpass=linear` - Video filter with linear lowpass filter
- `+ildct` - Interlaced discrete cosine transform algorithm
- `+ilme` - Interlaced motion estimation algorithm
- `prores_ks` - ProRes codec
- `profile:v 3` - ProRes HQ profile
- `vtag apch` - ProRes HQ video tag
- `mov` - QuickTime container format
- `pcm_s24le` - PCM signed 24-bit little-endian audio

### Deinterlacing a 1080i Source File to a 1080p ProRes File
```bash
ffmpeg -i 1080i50_SOURCE.mov \
-vf bwdif=mode=send_field:parity=auto:deint=all \
-c:v prores_ks \
-profile:v 3 \
-vtag apch \
-f mov \
-c:a pcm_s24le \
1080p50_FINAL.mov
```

**Command Breakdown:**
- `bwdif` - Bob Weaver deinterlacing filter
- `mode=send_field` - 1 frame per source field
- `parity=auto` - Automatically detect top or bottom field first
- `deint=all` - Deinterlace all frames

## FFMPEG as a Quality Analysis Tool

### VMAF: Video Multimethod Assessment Fusion
- Developed by Netflix
- Compares a degraded (compressed) video to its source (uncompressed)
- A score above 94 means the degradation will not be perceivable by general audiences
- A score above 84 is deemed acceptable for social media

### VMAF Command Line
```bash
ffmpeg -i compressed.mp4 -i source.mp4 -filter_complex libvmaf -f null -
```

**Command Breakdown:**
- First input: compressed file
- Second input: reference file (source)
- `libvmaf`: Apply VMAF filter
- `-f null -`: Do not modify the source files

## FFPLAY Introduction

### What is FFPLAY?
FFPLAY is a media player. It can read a wide variety of A/V assets - including file-based and streams.

### Basic FFPLAY Command Line
```bash
ffplay input.mov
```

### Advanced FFPLAY Command Line
```bash
ffplay 2997.mov -x 1280 -y 720 -noborder -left 100 -top 100 -loop 3
```

**Command Options:**
- `-x 1280 -y 720` - Specify size of player window
- `-noborder` - Remove player border
- `-left 100 -top 100` - Position player on desktop
- `-loop 3` - Play clip in a loop, 3 times

> Full list of options: https://ffmpeg.org/ffplay.html

### FFPLAY Keyboard Shortcuts (While Playing)
- `q`, `esc` - Quit
- `f` - Toggle full screen
- `p`, `space` - Pause
- `m` - Toggle mute
- `9`, `0` - Decrease and increase volume
- `a` - Cycle audio channel
- `v` - Cycle video channel
- `t` - Cycle subtitle channel

> Full list of shortcuts: https://ffmpeg.org/ffplay.html

## Secure Reliable Transport (SRT)
Playing, recording and streaming SRT with FFMPEG

### FFPLAY - Playing an SRT Stream
```bash
ffplay -i srt://rist01mtl.cbcrc.ca:8000
```

### FFMPEG - Recording an SRT Stream
```bash
ffmpeg -i srt://rist01tor.cbcrc.ca:8013 output.ts
```

> Tip: Press `q` to stop recording once initiated

### FFMPEG - Streaming a File to SRT
```bash
ffmpeg -i SOURCE.mov -c:v copy -f mpegts srt://225.10.10.1:1234
```

**Command Breakdown:**
- `-i SOURCE.mov` - Input source file
- `-c:v copy` - Copy video codec (no transcoding)
- `-f mpegts` - MPEG transport stream format
- `srt://225.10.10.1:1234` - Stream address and port

## Audio/Video Capture on macOS

### MacOS A/V Capture - List Available A/V Devices
```bash
ffmpeg -f avfoundation -list_devices true -i ""
```

**Command Breakdown:**
- `-f avfoundation` - AVFoundation filter
- `-list_devices true` - List audio and video devices
- `-i ""` - Leave input empty

### Example of an A/V Device List
```
[AVFoundation indev @ 0x159f06690] AVFoundation video devices:
[AVFoundation indev @ 0x159f06690] [0] MacBook Pro Camera
[AVFoundation indev @ 0x159f06690] [1] MacBook Pro Desk View Camera
[AVFoundation indev @ 0x159f06690] [2] iPhone Desk View Camera
[AVFoundation indev @ 0x159f06690] [3] iPhone Camera
[AVFoundation indev @ 0x159f06690] [4] Capture screen 0
[AVFoundation indev @ 0x159f06690] [5] Capture screen 1
[AVFoundation indev @ 0x159f06690] AVFoundation audio devices:
[AVFoundation indev @ 0x159f06690] [0] iPhone Microphone
[AVFoundation indev @ 0x159f06690] [1] MacBook Pro Microphone
```

### MacOS Capture - A/V Input Selection
```bash
ffmpeg -framerate 30.00 -f avfoundation -i "5:0" -c:v libx264 -r 30.00 output.mov
```

**Command Breakdown:**
- `-framerate 30.00` - Capture frame rate
- `-f avfoundation` - AVFoundation filter
- `-i "5:0"` - "video:audio" indices
- `-c:v libx264` - H.264 video codec
- `-r 30.00` - Output frame rate

### MacOS Capture and Stream to SRT
```bash
ffmpeg -f avfoundation -i "4:1" -c:v copy -f mpegts srt://225.10.10.1:1234
```

## Screen Capture on Windows

For more info: https://ffmpeg.org/ffmpeg-devices.html#gdigrab

```bash
ffmpeg -filter_complex ddagrab=video_size=1280x720:offset_x=100:offset_y=100,hwdownload,format=bgra -c:v libx264 -r 30.00 output.mov
```

**Command Breakdown:**
- `ddagrab` - Desktop Duplication API grabber
- `video_size=1280x720` - Window size
- `offset_x=100:offset_y=100` - Position from top left
- `hwdownload` - Hardware download
- `-c:v libx264` - H.264 video codec
- `-r 30.00` - Output frame rate

## FFPROBE - File Attributes Reader

### Basic FFPROBE Command Line
```bash
ffprobe input.mov
```

### Example Readout
```
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'input.mov':
  Metadata:
    major_brand     : qt  
    minor_version   : 537199360
    compatible_brands: qt  
    creation_time   : 2025-04-11T12:45:13.000000Z
  Duration: 00:00:19.29, start: 0.000000, bitrate: 21981 kb/s
  Stream #0:0[0x1](eng): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709, top coded first (swapped)), 1920x1080, 20010 kb/s, SAR 1:1 DAR 16:9, 29.97 fps, 29.97 tbr, 30k tbn (default)
      Metadata:
        creation_time   : 2025-04-11T12:45:13.000000Z
        handler_name    : Apple Video Media Handler
        vendor_id       : appl
        encoder         : H.264
        timecode        : 00:00:00:00
  Stream #0:1[0x2](eng): Audio: pcm_s16le (sowt / 0x74776F73), 48000 Hz, stereo, s16, 1536 kb/s (default)
      Metadata:
        creation_time   : 2025-04-11T12:45:13.000000Z
        handler_name    : Apple Sound Media Handler
        vendor_id       :     
        timecode        : 00:00:00:00
  Stream #0:2[0x3](eng): Data: none (tmcd / 0x64636D74), 0 kb/s (default)
      Metadata:
        creation_time   : 2025-04-11T12:45:13.000000Z
        handler_name    : Time Code Media Handler
        timecode        : 00:00:00:00
```

## References

- **FFMPEG Filters:** https://ffmpeg.org/ffmpeg-filters.html
- **H.264 encoding guide:** https://trac.ffmpeg.org/wiki/Encode/H.264
- **HEVC encoding guide:** https://trac.ffmpeg.org/wiki/Encode/H.265
- **ProRes encoding guide:** https://github.com/oyvindln/vhs-decode/wiki/ProRes-The-Definitive-FFmpeg-Guide
- **FFMPEG Audio formats:** https://trac.ffmpeg.org/wiki/audio%20types
- **VMAF:** https://jina-liu.medium.com/a-practical-guide-for-vmaf-481b4d420d9c
- **Screen Capture:** https://trac.ffmpeg.org/wiki/Capture/Desktop

## Useful Command Examples

### Break down a large file in 30s segments:
```bash
ffmpeg -i input.ts -c:v copy -c:a copy -map 0 -f segment -segment_time 30 -reset_timestamps 1 output%03d.ts
```

### Generate a 1080p30 test pattern that lasts 30 seconds:

```bash
ffmpeg -f lavfi -i testsrc=size=hd1080:rate=30:duration=30 testsrc.mp4
```
