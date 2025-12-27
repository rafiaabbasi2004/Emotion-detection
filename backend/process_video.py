# process_video.py - Video Processing
import cv2
import numpy as np
from collections import Counter
import pandas as pd
from utils import create_video_statistics_chart, format_video_result_text

def process_video_file(video_path, detector, progress_callback=None):
    """
    Process video file for emotion detection
    
    Args:
        video_path:  Path to video file
        detector:  EmotionDetector instance
        progress_callback: Optional function to report progress
        
    Returns: 
        output_path: Path to processed video
        chart_image: PIL Image of statistics
        result_text: Markdown formatted results
    """
    if video_path is None:
        return None, None, "⚠️ Please upload a video first"
    
    print(f"🎬 Processing video: {video_path}")
    
    if progress_callback:
        progress_callback(0, desc="Opening video...")
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None, None, "❌ Could not open video file"
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    # Defensive defaults and logging for problematic videos
    if fps <= 0:
        print(f"[DEBUG] Warning: detected fps={fps}. Falling back to 25 fps")
        fps = 25
    if width <= 0 or height <= 0:
        print(f"[DEBUG] Warning: detected resolution {width}x{height}. Will infer from first frame")
    
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {fps}")
    print(f"   Total frames: {total_frames}")
    
    # Create video writer - use outputs directory
    import os
    output_dir = 'outputs'
    os.makedirs(output_dir, exist_ok=True)
    # Use a unique temporary output filename to avoid collisions
    import time
    output_path = os.path.join(output_dir, f'temp_output_video_{int(time.time())}.mp4')
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    if not out.isOpened():
        print("❌ Error: Could not create video writer")
        cap.release()
        return None, None, "❌ Could not create output video file"
    
    # Storage
    emotion_timeline = []
    emotion_history = []  # For temporal smoothing
    frame_count = 0
    
    # Process frames
    while True: 
        ret, frame = cap.read()
        if not ret: 
            break
        
        display_frame = frame.copy()
        # If width/height were zero, infer from first valid frame
        if width <= 0 or height <= 0:
            try:
                height, width = frame.shape[:2]
                print(f"[DEBUG] Inferred resolution from frame: {width}x{height}")
                # Re-create writer with correct size if needed
                if out.isOpened():
                    out.release()
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
                if not out.isOpened():
                    print("❌ Error: Could not create video writer after inferring resolution")
                    cap.release()
                    return None, None, "❌ Could not create output video file after inferring resolution"
            except Exception as e:
                print(f"[DEBUG] Failed to infer resolution: {e}")
                # continue and attempt to process, but writing may fail
        
        # Detect faces
        faces, gray = detector. detect_faces(frame)
        
        # Process each face
        for (x, y, w, h) in faces:
            try:
                face_img = gray[y:y+h, x:x+w]
                emotion, confidence, probs = detector. predict_emotion(face_img)
                
                # Temporal smoothing (use history to smooth predictions)
                emotion_history.append(emotion)
                if len(emotion_history) > 5:
                    emotion_history. pop(0)
                
                # Use most common recent emotion
                if len(emotion_history) >= 3:
                    emotion = Counter(emotion_history).most_common(1)[0][0]
                
                # Draw overlay
                display_frame = detector.draw_emotion_overlay(
                    display_frame, x, y, w, h, emotion, confidence
                )
                
                # Store in timeline
                try:
                    emotion_timeline.append({
                        'frame': frame_count,
                        'time': frame_count / fps if fps > 0 else 0,
                        'emotion': emotion,
                        'confidence': confidence
                    })
                except Exception as _et:
                    print(f"[DEBUG] Could not append to emotion_timeline: {_et}")
                
            except Exception as e:
                print(f"   Error processing face:  {e}")
        
        # Add header overlay
        overlay = display_frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, 70), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, display_frame, 0.3, 0, display_frame)
        
        # Add text to header
        cv2.putText(display_frame, "EMOTION DETECTION", (20, 40), 
                   cv2.FONT_HERSHEY_DUPLEX, 1.2, (255, 255, 255), 2)
        cv2.putText(display_frame, f"Frame: {frame_count+1}/{total_frames}", 
                   (width-250, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if len(faces) > 0:
            cv2.putText(display_frame, f"Faces: {len(faces)}", 
                       (width-250, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Write frame (ensure frame size matches writer expectations)
        try:
            if out.isOpened():
                # Resize if mismatch
                h, w = display_frame.shape[:2]
                if (w, h) != (width, height):
                    display_frame = cv2.resize(display_frame, (width, height))
                out.write(display_frame)
            else:
                print("[DEBUG] Skipping write because writer not opened")
        except Exception as e:
            print(f"   Error writing frame {frame_count}: {e}")
        
        frame_count += 1
        
        # Report progress
        if progress_callback and total_frames > 0 and frame_count % 10 == 0:
            progress = frame_count / total_frames
            try:
                progress_callback(progress, desc=f"Processing frame {frame_count}/{total_frames}")
            except Exception:
                pass
        elif progress_callback and total_frames == 0 and frame_count % 10 == 0:
            # Fallback progress when total_frames unknown
            try:
                progress_callback(min(0.99, frame_count / (frame_count + 30)), desc=f"Processing frame {frame_count}")
            except Exception:
                pass
    
    # Cleanup
    cap.release()
    out.release()
    
    # Verify output file was created
    if not os.path.exists(output_path):
        print(f"❌ Error: Output video file was not created at {output_path}")
        return None, None, "❌ Failed to create output video file"
    
    print(f"✅ Video processing complete! {frame_count} frames processed")
    print(f"   Output saved to: {output_path}")
    
    # Create statistics
    if len(emotion_timeline) > 0:
        try:
            df = pd.DataFrame(emotion_timeline)
            emotion_counts = df['emotion'].value_counts()
            
            # Create chart
            chart_image = create_video_statistics_chart(emotion_counts)
            
            # Format text
            result_text = format_video_result_text(
                frame_count, emotion_timeline, emotion_counts
            )
            
            return output_path, chart_image, result_text
        except Exception as e:
            print(f"❌ Error creating statistics: {e}")
            # Still return the video even if stats fail
            return output_path, None, f"✅ Video processed ({frame_count} frames) but statistics failed"
    
    return output_path, None, f"✅ Video processed ({frame_count} frames) but no emotions detected"