# backend/app.py - Flask REST API for Emotion Detection
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import base64
from io import BytesIO
from PIL import Image
import numpy as np
import cv2
try:
    from flask_socketio import SocketIO, emit
    SOCKETIO_AVAILABLE = True
except Exception:
    SOCKETIO_AVAILABLE = False

from model import EmotionDetector
from process_image import process_single_image
from process_video import process_video_file

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize SocketIO if available (optional, for low-latency live streaming)
socketio = None
if SOCKETIO_AVAILABLE:
    socketio = SocketIO(app, cors_allowed_origins='*')

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize emotion detector
print("="*70)
print("🎭 INITIALIZING EMOTION DETECTION API")
print("="*70)
detector = EmotionDetector(model_path='best_model.pth')
print("✅ API Ready!\n")

def allowed_file(filename, extensions):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in extensions

def pil_to_base64(pil_image):
    """Convert PIL image to base64 string"""
    buffered = BytesIO()
    pil_image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

# ==================== ROUTES ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_accuracy': detector.model_accuracy,
        'device': str(detector.device),
        'emotions': detector.emotions
    })

@app.route('/api/detect-image', methods=['POST'])
def detect_image():
    """
    Detect emotion in uploaded image
    
    Expects: multipart/form-data with 'image' file
    Returns: JSON with emotion data, result image, and chart
    """
    try:
        # Debug: log request content-type, headers, and incoming fields
        try:
            print(f"[DEBUG] Incoming request Content-Type: {request.content_type}")
            print(f"[DEBUG] Request headers: {dict(request.headers)}")
            print(f"[DEBUG] Request content length: {request.content_length}")
            print(f"[DEBUG] Form keys: {list(request.form.keys())}")
            print(f"[DEBUG] Files keys: {list(request.files.keys())}")
        except Exception as _d:
            print(f"[DEBUG] Could not print request debug info: {_d}")

        # Check if image file is present
        if 'image' not in request.files:
            # Return helpful debug info for client-side troubleshooting
            debug_info = {
                'content_type': request.content_type,
                'files': list(request.files.keys()),
                'form': list(request.form.keys())
            }
            print(f"[DEBUG] No 'image' in request.files. Debug info: {debug_info}")
            return jsonify({'error': 'No image file provided', 'debug': debug_info}), 400
        
        file = request.files['image']
        # More debug info about the uploaded file
        try:
            print(f"[DEBUG] Uploaded file.filename: {file.filename}")
            print(f"[DEBUG] Uploaded file.content_type: {getattr(file, 'content_type', None)}")
            # Check extension debug
            filename_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            print(f"[DEBUG] Uploaded file extension: '{filename_ext}'")
            print(f"[DEBUG] allowed_file check: {allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS)}")
        except Exception as _fdbg:
            print(f"[DEBUG] Could not print uploaded file debug info: {_fdbg}")
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Allow files with no filename extension if the content-type indicates an image
        is_allowed_by_name = allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS)
        content_type = getattr(file, 'content_type', None)
        is_image_content_type = isinstance(content_type, str) and content_type.startswith('image/')

        if not is_allowed_by_name and not is_image_content_type:
            debug_info = {
                'filename': file.filename,
                'extension': filename_ext,
                'content_type': content_type,
                'allowed_extensions': list(ALLOWED_IMAGE_EXTENSIONS)
            }
            print(f"[DEBUG] Invalid file type. Debug: {debug_info}")
            return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, BMP', 'debug': debug_info}), 400
        elif not is_allowed_by_name and is_image_content_type:
            print(f"[DEBUG] Filename extension missing/invalid but content-type indicates image ({content_type}). Proceeding.")
        
        print(f"📸 Processing image: {file.filename}")
        
        # Read image
        try:
            image_bytes = file.read()
            image = Image.open(BytesIO(image_bytes))
            print(f"   Image size: {image.size}, Mode: {image.mode}")
        except Exception as img_error:
            print(f"❌ Error reading image: {img_error}")
            return jsonify({'error': f'Could not read image file: {str(img_error)}'}), 400
        
        # Process image
        try:
            result_data = process_single_image(image, detector)
        except Exception as proc_error:
            import traceback
            error_details = traceback.format_exc()
            print(f"❌ Error during image processing: {proc_error}")
            print(f"Error details:\n{error_details}")
            return jsonify({
                'error': f'Image processing failed: {str(proc_error)}',
                'details': 'Check server logs for more information'
            }), 500
        
        # Unpack result data
        if isinstance(result_data, dict):
            result_image = result_data.get('result_image')
            chart_image = result_data.get('chart_image')
            result_text = result_data.get('result_text')
            emotion = result_data.get('emotion')
            confidence = result_data.get('confidence')
            num_faces = result_data.get('num_faces')
        else:
            # Old format compatibility
            result_image, chart_image, result_text = result_data
            emotion = None
            confidence = None
            num_faces = None
        
        if result_image is None:
            return jsonify({
                'success': False,
                'message': result_text if isinstance(result_text, str) else "Processing failed"
            }), 200
        
        # Convert images to base64
        try:
            result_image_b64 = pil_to_base64(result_image)
            chart_image_b64 = pil_to_base64(chart_image) if chart_image else None
        except Exception as conv_error:
            print(f"❌ Error converting images to base64: {conv_error}")
            return jsonify({'error': f'Image conversion failed: {str(conv_error)}'}), 500
        
        print(f"✅ Image processed successfully: {emotion} ({confidence}%)")
        
        return jsonify({
            'success': True,
            'emotion': emotion,
            'confidence': confidence,
            'num_faces': num_faces,
            'result_image': result_image_b64,
            'chart_image': chart_image_b64,
            'result_text': result_text
        })
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ Error processing image: {e}")
        print(f"Error details:\n{error_details}")
        return jsonify({
            'error': str(e),
            'details': 'Check server logs for more information'
        }), 500


# --- SocketIO handlers for live streaming (optional) ---
if SOCKETIO_AVAILABLE:
    @socketio.on('connect')
    def _on_connect():
        print('[SOCKET] Client connected')

    @socketio.on('disconnect')
    def _on_disconnect():
        print('[SOCKET] Client disconnected')

    @socketio.on('frame')
    def handle_frame(frame_data):
        """Receive binary frame data (bytes/blob) from client, process, and emit result."""
        try:
            import time
            # frame_data may come as bytes or bytearray
            if isinstance(frame_data, (bytes, bytearray)):
                img_bytes = bytes(frame_data)
            else:
                # If it's a list buffer from some clients, convert
                try:
                    img_bytes = bytes(frame_data)
                except Exception:
                    # If it's a base64 string
                    img_bytes = base64.b64decode(frame_data)

            image = Image.open(BytesIO(img_bytes)).convert('RGB')
            t0 = time.time()
            result = process_single_image(image, detector)
            t1 = time.time()
            elapsed = (t1 - t0) * 1000.0
            print(f"[SOCKET] Frame processed in {elapsed:.1f} ms")
            if isinstance(result, dict):
                result_image = result.get('result_image')
                # Convert PIL Image to base64 if needed
                if isinstance(result_image, Image.Image):
                    result_image = pil_to_base64(result_image)
                emit('frame_result', {'success': True, 'result_image': result_image, 'latency_ms': elapsed})
            else:
                emit('frame_result', {'success': False, 'error': 'Processing returned unexpected format', 'latency_ms': elapsed})
        except Exception as e:
            import traceback
            print(f"[SOCKET] Error processing frame: {e}")
            traceback.print_exc()
            emit('frame_result', {'success': False, 'error': str(e)})

@app.route('/api/detect-video', methods=['POST'])
def detect_video():
    """
    Detect emotions in uploaded video
    
    Expects: multipart/form-data with 'video' file
    Returns: JSON with video statistics and processed video path
    """
    video_path = None
    
    try:
        # Check if video file is present
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
        
        file = request.files['video']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename, ALLOWED_VIDEO_EXTENSIONS):
            return jsonify({'error': 'Invalid file type. Allowed: MP4, AVI, MOV'}), 400
        
        # Save uploaded video
        filename = secure_filename(file.filename)
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(video_path)
        
        print(f"🎬 Processing video: {filename}")
        
        # Process video (without progress callback for API)
        output_path, chart_image, result_text = process_video_file(video_path, detector, progress_callback=None)
        
        if output_path is None:
            # Cleanup uploaded file
            if os.path.exists(video_path):
                try:
                    os.remove(video_path)
                except:
                    pass
            return jsonify({
                'success': False,
                'message': result_text
            }), 200
        
        # Move/rename output to final location (use replace to overwrite safely on Windows)
        output_filename = f"processed_{filename}"
        final_output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

        # Check if output was created and move it
        if os.path.exists(output_path):
            try:
                # Use os.replace which atomically replaces destination if it exists
                os.replace(output_path, final_output_path)
            except Exception as mv_err:
                print(f"[DEBUG] Could not replace output file: {mv_err}. Attempting fallback.")
                try:
                    if os.path.exists(final_output_path):
                        os.remove(final_output_path)
                    os.replace(output_path, final_output_path)
                except Exception as final_err:
                    print(f"[DEBUG] Fallback move also failed: {final_err}")
                    # Cleanup uploaded file
                    if os.path.exists(video_path):
                        try:
                            os.remove(video_path)
                        except:
                            pass
                    return jsonify({
                        'success': False,
                        'message': 'Failed to move processed video to outputs folder'
                    }), 500
        else:
            # Cleanup uploaded file
            if os.path.exists(video_path):
                try:
                    os.remove(video_path)
                except:
                    pass
            return jsonify({
                'success': False,
                'message': 'Failed to create processed video'
            }), 500
        
        # Convert chart to base64
        chart_image_b64 = pil_to_base64(chart_image) if chart_image else None
        
        # Parse result text to extract dominant emotion
        dominant_emotion = None
        for line in result_text.split('\n'):
            if 'Dominant Emotion:' in line:
                dominant_emotion = line.split('**')[-2].strip()
                break
        
        return jsonify({
            'success': True,
            'output_filename': output_filename,
            'chart_image': chart_image_b64,
            'result_text': result_text,
            'dominant_emotion': dominant_emotion
        })
        
    except Exception as e:
        import traceback
import utils.transport
import utils.session
        error_details = traceback.format_exc()
        print(f"❌ Error processing video: {e}")
        print(f"Error details:\n{error_details}")
        return jsonify({
            'error': str(e),
            'details': 'Check server logs for more information'
        }), 500
    finally:
        # Cleanup uploaded file
        if video_path and os.path.exists(video_path):
            try:
                os.remove(video_path)
                print(f"   Cleaned up uploaded file: {video_path}")
            except Exception as cleanup_error:
                print(f"   Warning: Could not cleanup {video_path}: {cleanup_error}")

@app.route('/api/download-video/<filename>', methods=['GET'])
def download_video(filename):
    """Download processed video"""
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/video/<filename>', methods=['GET'])
def serve_video_inline(filename):
    """Serve processed video for inline playback in browser"""
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        if os.path.exists(file_path):
            # as_attachment=False will allow the browser to play the video inline
            return send_file(file_path, as_attachment=False)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== MAIN ====================

if __name__ == '__main__':
    print("="*70)
    print("🚀 STARTING FLASK API SERVER")
    print("="*70)
    print("\n🌐 API will be available at: http://localhost:5000")
    print("📡 Endpoints:")
    print("   - GET  /api/health")
    print("   - POST /api/detect-image")
    print("   - POST /api/detect-video")
    print("   - GET  /api/download-video/<filename>")
    print("\n💡 Press Ctrl+C to stop\n")
    print("="*70 + "\n")
    
    # If SocketIO is available, run using socketio to enable websocket support
    if SOCKETIO_AVAILABLE and socketio is not None:
        print('[INFO] Starting server with SocketIO support')
        # Use eventlet/gevent if installed (SocketIO will handle it), debug kept as False for socketio.run
        socketio.run(app, host='0.0.0.0', port=5000, debug=True)
    else:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True
        )
