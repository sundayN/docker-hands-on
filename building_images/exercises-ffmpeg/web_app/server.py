#!/usr/bin/env python3
"""
FFmpeg Web Service - Main Server File

This module provides a Flask web application that serves as a front-end
for FFmpeg video processing capabilities.
"""

import os
import sys
import logging
import tempfile
import time
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import video processor functionality
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from video_processor import process_video

# Setup Flask application
app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')

# Enable CORS for API endpoints
CORS(app)

# Configure application from environment variables
app.config['PORT'] = int(os.environ.get('PORT', 8080))
app.config['MAX_FILE_SIZE'] = os.environ.get('MAX_FILE_SIZE', '500MB')
app.config['ALLOWED_FORMATS'] = os.environ.get('ALLOWED_FORMATS', 'mp4,mov,avi,mkv,ts').split(',')
app.config['OUTPUT_DIR'] = os.environ.get('OUTPUT_DIR', '/output')
app.config['INPUT_DIR'] = os.environ.get('INPUT_DIR', '/data')
app.config['UPLOAD_FOLDER'] = os.path.join(app.config['INPUT_DIR'], 'uploads')

# Ensure directories exist
os.makedirs(app.config['OUTPUT_DIR'], exist_ok=True)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Configure logging
log_level = getattr(logging, os.environ.get('LOG_LEVEL', 'INFO').upper())
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('ffmpeg-web')

def allowed_file(filename):
    """Check if the file has an allowed extension"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_FORMATS']

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file uploads and process videos"""
    # Check if a file was included in the request
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    # Check if a file was actually selected
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    # Check if the file format is allowed
    if file and allowed_file(file.filename):
        # Secure the filename to prevent path traversal attacks
        filename = secure_filename(file.filename)
        timestamp = int(time.time())
        safe_filename = f"{timestamp}_{filename}"
        
        # Save the uploaded file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        file.save(file_path)
        
        # Create an output directory specific to this upload
        output_dir = os.path.join(app.config['OUTPUT_DIR'], f"job_{timestamp}")
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            # Process the video using our processor
            logger.info(f"Processing {file_path} to {output_dir}")
            success = process_video(file_path, output_dir)
            
            if success:
                # List all generated files
                output_files = os.listdir(output_dir)
                
                return jsonify({
                    'message': 'Processing complete',
                    'input_file': filename,
                    'job_id': f"job_{timestamp}",
                    'output_files': output_files
                })
            else:
                return jsonify({'error': 'Processing failed'}), 500
                
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'File format not allowed'}), 400

@app.route('/jobs/<job_id>/files/<filename>')
def download_file(job_id, filename):
    """Download a processed file"""
    job_dir = os.path.join(app.config['OUTPUT_DIR'], job_id)
    if os.path.exists(job_dir) and os.path.isdir(job_dir):
        return send_from_directory(job_dir, filename, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/jobs')
def list_jobs():
    """List all processing jobs"""
    jobs = []
    output_dir = app.config['OUTPUT_DIR']
    
    if os.path.exists(output_dir):
        for item in os.listdir(output_dir):
            job_dir = os.path.join(output_dir, item)
            if os.path.isdir(job_dir) and item.startswith('job_'):
                files = os.listdir(job_dir)
                jobs.append({
                    'job_id': item,
                    'timestamp': item.split('_')[1],
                    'files': files
                })
    
    return jsonify({'jobs': jobs})

@app.route('/status')
def status():
    """Simple status endpoint to check if service is running"""
    return jsonify({
        'status': 'running',
        'version': '1.0.0',
        'allowed_formats': app.config['ALLOWED_FORMATS'],
        'max_file_size': app.config['MAX_FILE_SIZE']
    })

if __name__ == '__main__':
    # Start the Flask development server
    app.run(host='0.0.0.0', port=app.config['PORT'], debug=False)
