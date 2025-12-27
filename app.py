# app.py - Main Gradio Web Application
import gradio as gr
from model import EmotionDetector
from process_image import process_single_image
from process_video import process_video_file

import utils.transport
import utils.session
print("="*70)
print("🎭 EMOTION DETECTION WEB APPLICATION")
print("="*70)

# Initialize detector
detector = EmotionDetector(model_path='best_model.pth')

# ==================== GRADIO INTERFACE ====================

# Custom CSS for styling
custom_css = """
. header {
    text-align:  center;
    padding: 30px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 15px;
    margin-bottom: 30px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}
.instructions {
    background-color: #f0f8ff;
    padding: 20px;
    border-radius:  10px;
    border-left: 5px solid #667eea;
    margin:  20px 0;
}
"""

# Wrapper functions for Gradio
def gradio_process_image(image):
    """Wrapper for image processing"""
    return process_single_image(image, detector)

def gradio_process_video(video, progress=gr.Progress()):
    """Wrapper for video processing with progress"""
    return process_video_file(video, detector, progress)

# Create Gradio interface (compatible version)
with gr.Blocks(title="🎭 Emotion Detection") as app:
    
    # Inject CSS
    gr.HTML(f"""
        <style>
        {custom_css}
        </style>
    """)
    
    # Header
    gr.HTML("""
        <div class="header">
            <h1>🎭 Emotion Detection System</h1>
            <p style="font-size: 18px; margin-top: 10px;">
                Powered by ResNet-34 | Trained on FER-2013 Dataset
            </p>
            <p style="font-size: 14px; opacity: 0.9; margin-top: 5px;">
                Detect 7 emotions: Angry, Disgust, Fear, Happy, Neutral, Sad, Surprise
            </p>
        </div>
    """)
    
    # Main tabs
    with gr.Tabs():
        
        # ==================== IMAGE TAB ====================
        with gr. Tab("📸 Image Detection"):
            
            gr.Markdown("""
            <div class="instructions">
            <h3>📸 How to Use Image Detection: </h3>
            <ol>
                <li>Upload an image using the upload box below</li>
                <li>Click the "🔍 Detect Emotion" button</li>
                <li>View results:  emotion overlay, probability chart, and statistics</li>
            </ol>
            <p><strong>💡 Tips:</strong> Use clear frontal face images with good lighting for best results</p>
            </div>
            """)
            
            with gr.Row():
                with gr.Column():
                    image_input = gr.Image(
                        type="pil", 
                        label="📤 Upload Image"
                    )
                    image_button = gr.Button(
                        "🔍 Detect Emotion", 
                        variant="primary"
                    )
                    gr.Markdown("""
                    **Supported formats:** JPG, PNG, BMP  
                    **Best results:** Clear frontal face, good lighting
                    """)
                
                with gr.Column():
                    image_output = gr.Image(
                        label="🎯 Result with Emotion Overlay"
                    )
            
            with gr.Row():
                with gr.Column():
                    chart_output = gr.Image(
                        label="📊 Emotion Probabilities"
                    )
                
                with gr.Column():
                    image_result_text = gr.Markdown(
                        label="📝 Detection Results"
                    )
            
            # Connect image button
            image_button.click(
                fn=gradio_process_image,
                inputs=[image_input],
                outputs=[image_output, chart_output, image_result_text]
            )
        
        # ==================== VIDEO TAB ====================
        with gr. Tab("📹 Video Detection"):
            
            gr.Markdown("""
            <div class="instructions">
            <h3>📹 How to Use Video Detection:</h3>
            <ol>
                <li>Upload a video file using the upload box below</li>
                <li>Click the "🎬 Process Video" button</li>
                <li>Wait for processing (progress bar will show status)</li>
                <li>Download the processed video with emotion overlays</li>
            </ol>
            <p><strong>💡 Tips:</strong> Videos between 5-60 seconds work best.  Longer videos take more time to process. </p>
            </div>
            """)
            
            with gr.Row():
                with gr.Column():
                    video_input = gr.Video(
                        label="📤 Upload Video"
                    )
                    video_button = gr.Button(
                        "🎬 Process Video", 
                        variant="primary"
                    )
                    gr.Markdown("""
                    **Supported formats:** MP4, AVI, MOV  
                    **Recommended:** 5-60 seconds, clear faces
                    """)
                
                with gr.Column():
                    video_output = gr.Video(
                        label="🎯 Processed Video with Overlays"
                    )
            
            with gr.Row():
                with gr.Column():
                    video_chart = gr.Image(
                        label="📊 Emotion Statistics"
                    )
                
                with gr.Column():
                    video_result_text = gr.Markdown(
                        label="📝 Analysis Results"
                    )
            
            # Connect video button
            video_button.click(
                fn=gradio_process_video,
                inputs=[video_input],
                outputs=[video_output, video_chart, video_result_text]
            )
        
        # ==================== ABOUT TAB ====================
        with gr.Tab("ℹ️ About"):
            gr.Markdown(f"""
            # About This System
            
            This emotion detection system uses deep learning to recognize human emotions from facial expressions. 
            
            ## 🤖 Model Information
            
            - **Architecture:** ResNet-34 (Modified)
            - **Training Dataset:** FER-2013 (35,887 images)
            - **Validation Accuracy:** {detector.model_accuracy:.2f}%
            - **Number of Classes:** 7 emotions
            - **Input Size:** 224x224 grayscale
            - **Framework:** PyTorch
            - **Device:** {detector.device}
            
            ## 🎭 Detected Emotions
            
            The system can detect **7 different emotions**:
            
            | Emotion | Color | Description |
            |---------|-------|-------------|
            | 😠 **Angry** | Red | Anger, frustration, annoyance |
            | 🤢 **Disgust** | Purple | Disgust, revulsion, dislike |
            | 😨 **Fear** | Magenta | Fear, anxiety, worry |
            | 😊 **Happy** | Green | Joy, happiness, contentment |
            | 😐 **Neutral** | Gray | Neutral, calm expression |
            | 😢 **Sad** | Orange | Sadness, sorrow, grief |
            | 😲 **Surprise** | Cyan | Surprise, shock, amazement |
            
            ## ✨ Features
            
            ### 📸 Image Detection
            - ✅ Single or multiple face detection
            - ✅ Real-time emotion classification
            - ✅ Confidence scores for each prediction
            - ✅ Probability distribution visualization
            - ✅ Color-coded bounding boxes
            
            ### 📹 Video Detection
            - ✅ Frame-by-frame emotion tracking
            - ✅ Temporal smoothing for stable predictions
            - ✅ Video overlay with emotion labels
            - ✅ Statistical analysis and charts
            - ✅ Downloadable processed video
            
            ## 💡 Tips for Best Results
            
            ### For Images:
            1. **Face Visibility:** Ensure face is clearly visible and frontal
            2. **Lighting:** Use good, even lighting (avoid shadows)
            3. **Size:** Face should be at least 50x50 pixels
            4. **Obstructions:** Remove sunglasses, masks, or heavy makeup
            5. **Expression:** Make clear, expressive faces
            
            ### For Videos:
            1. **Duration:** 5-60 seconds works best
            2. **Quality:** Higher resolution = better detection
            3. **Stability:** Keep camera steady
            4. **Faces:** Ensure faces are visible throughout
            5. **Processing:** Longer videos take more time
            
            ## 🔧 Technical Details
            
            - **Base Architecture:** ResNet-34 with custom modifications
            - **Input:** Grayscale images (224x224)
            - **Preprocessing:** Normalization (mean=0.5, std=0.5)
            - **Face Detection:** Haar Cascade Classifier (OpenCV)
            - **Output:** 7-class softmax probabilities
            
            ---
            
            **Built with ❤️ using PyTorch • Gradio • OpenCV**
            
            *Emotion Detection System © 2025*
            """)
    
    # Footer
    gr.HTML("""
        <div style="text-align: center; padding: 20px; color: #666; margin-top: 30px; border-top: 1px solid #ddd;">
            <p><strong>🎭 Emotion Detection System</strong></p>
            <p style="font-size: 12px;">Powered by ResNet-34 | FER-2013 Dataset</p>
        </div>
    """)

# ==================== LAUNCH ====================
if __name__ == "__main__": 
    print("\n" + "="*70)
    print("🚀 LAUNCHING WEB APPLICATION")
    print("="*70)
    print("\n📱 The app will open in your browser")
    print("🌐 Local URL:  http://127.0.0.1:7860")
    print("🔗 Public share link will be generated")
    print("\n💡 Press Ctrl+C in terminal to stop\n")
    print("="*70 + "\n")
    
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        debug=True
    )