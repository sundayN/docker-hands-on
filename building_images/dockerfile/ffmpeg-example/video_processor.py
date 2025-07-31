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
