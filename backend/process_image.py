# process_image.py - Image Processing
import cv2
import numpy as np
from PIL import Image
from utils import create_probability_chart, format_result_text

def process_single_image(image_pil, detector):
    """
    Process a single image for emotion detection
    
    Args: 
        image_pil: PIL Image
        detector: EmotionDetector instance
        
    Returns:
        dict: {
            'result_image': PIL Image with overlay,
            'chart_image': PIL Image of probability chart,
            'result_text': Markdown formatted results,
            'emotion': str emotion name,
            'confidence': float confidence percentage,
            'num_faces': int number of faces detected
        }
    """
    if image_pil is None:
        return {
            'result_image': None,
            'chart_image': None,
            'result_text': "⚠️ Please upload an image first",
            'emotion': None,
            'confidence': None,
            'num_faces': 0
        }
    
    print("🖼️ Processing image...")
    
    try:
        # Convert PIL to OpenCV format (BGR)
        img_array = np.array(image_pil)
        print(f"   Image array shape: {img_array.shape}, dtype: {img_array.dtype}")
        
        # Handle different image formats
        if len(img_array.shape) == 2:  # Grayscale
            img_bgr = cv2.cvtColor(img_array, cv2.COLOR_GRAY2BGR)
        elif len(img_array.shape) == 3:
            if img_array.shape[2] == 4:  # RGBA
                img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGBA2BGR)
            elif img_array.shape[2] == 3:  # RGB
                img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            else:
                print(f"❌ Unexpected number of channels: {img_array.shape[2]}")
                return {
                    'result_image': None,
                    'chart_image': None,
                    'result_text': f"❌ Unsupported image format: {img_array.shape[2]} channels",
                    'emotion': None,
                    'confidence': None,
                    'num_faces': 0
                }
        else:
            print(f"❌ Unexpected image shape: {img_array.shape}")
            return {
                'result_image': None,
                'chart_image': None,
                'result_text': f"❌ Unsupported image shape: {img_array.shape}",
                'emotion': None,
                'confidence': None,
                'num_faces': 0
            }
    except Exception as e:
        print(f"❌ Error converting image format: {e}")
        return {
            'result_image': None,
            'chart_image': None,
            'result_text': f"❌ Image format conversion failed: {str(e)}",
            'emotion': None,
            'confidence': None,
            'num_faces': 0
        }
    
    # Detect faces
    try:
        faces, gray = detector.detect_faces(img_bgr)
    except Exception as e:
        print(f"❌ Error detecting faces: {e}")
        return {
            'result_image': None,
            'chart_image': None,
            'result_text': f"❌ Face detection failed: {str(e)}",
            'emotion': None,
            'confidence': None,
            'num_faces': 0
        }
    
    if len(faces) == 0:
        print("   No faces detected in image")
        return {
            'result_image': image_pil,
            'chart_image': None,
            'result_text': "❌ No face detected. Please upload an image with a clear frontal face.",
            'emotion': None,
            'confidence': None,
            'num_faces': 0
        }
    
    print(f"   Found {len(faces)} face(s)")
    
    try:
        # Process the largest face
        (x, y, w, h) = max(faces, key=lambda f: f[2] * f[3])
        face_img = gray[y:y+h, x:x+w]
        
        # Predict emotion
        emotion, confidence, probs = detector.predict_emotion(face_img)
        confidence_percent = confidence * 100  # Convert to percentage
        print(f"   Detected: {emotion} ({confidence_percent:.1f}%)")
    except Exception as e:
        print(f"❌ Error predicting emotion: {e}")
        return {
            'result_image': None,
            'chart_image': None,
            'result_text': f"❌ Emotion prediction failed: {str(e)}",
            'emotion': None,
            'confidence': None,
            'num_faces': len(faces)
        }
    
    try:
        # Draw overlay on image
        img_with_overlay = detector.draw_emotion_overlay(
            img_bgr.copy(), x, y, w, h, emotion, confidence
        )
        
        # Convert back to RGB for display
        img_rgb = cv2.cvtColor(img_with_overlay, cv2.COLOR_BGR2RGB)
        result_image = Image.fromarray(img_rgb)
    except Exception as e:
        print(f"❌ Error drawing overlay: {e}")
        # Return original image if overlay fails
        result_image = image_pil
    
    try:
        # Create probability chart
        chart_image = create_probability_chart(
            detector.emotions, probs, emotion
        )
    except Exception as e:
        print(f"⚠️ Warning: Could not create probability chart: {e}")
        chart_image = None
    
    try:
        # Get top 3 emotions
        top_indices = np.argsort(probs)[-3:][::-1]
        top_emotions = [(detector.emotions[i], probs[i]) for i in top_indices]
        
        # Format result text
        result_text = format_result_text(
            emotion, confidence, len(faces), top_emotions
        )
    except Exception as e:
        print(f"⚠️ Warning: Could not format results: {e}")
        result_text = f"## 🎭 Detection Results\n\n**Detected Emotion:** {emotion}\n**Confidence:** {confidence_percent:.1f}%\n**Faces Detected:** {len(faces)}"
    
    print("✅ Image processing complete")
    
    # Return dictionary with all data
    return {
        'result_image': result_image,
        'chart_image': chart_image,
        'result_text': result_text,
        'emotion': emotion,
        'confidence': confidence_percent,  # Return as percentage
        'num_faces': len(faces)
    }