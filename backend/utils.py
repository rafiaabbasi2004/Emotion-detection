# utils.py - Utility Functions
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import io

def create_probability_chart(emotions, probabilities, detected_emotion):
    """
    Create horizontal bar chart of emotion probabilities
    
    Args: 
        emotions: List of emotion names
        probabilities: Array of probabilities
        detected_emotion: The detected emotion (for title)
        
    Returns:
        PIL Image of the chart
    """
    try:
        # Color palette
        colors = ['#e74c3c', '#9b59b6', '#3498db', '#2ecc71', 
                  '#95a5a6', '#f39c12', '#1abc9c']
        
        # Create figure
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create horizontal bars
        bars = ax.barh(emotions, probabilities, color=colors)
        
        # Customize chart
        ax.set_xlabel('Confidence Score', fontweight='bold', fontsize=12)
        ax.set_xlim(0, 1)
        ax.set_title(f'Emotion Probabilities - Detected: {detected_emotion}', 
                    fontweight='bold', fontsize=14, pad=20)
        
        # Add percentage labels on bars
        for bar, prob in zip(bars, probabilities):
            width = bar.get_width()
            ax.text(width + 0.02, bar.get_y() + bar.get_height()/2, 
                   f'{prob*100:.1f}%', 
                   va='center', fontweight='bold', fontsize=10)
        
        # Add grid
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Tight layout
        plt.tight_layout()
        
        # Convert to PIL Image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        chart_img = Image.open(buf)
        plt.close(fig)
        
        return chart_img
    except Exception as e:
        print(f"Error creating probability chart: {e}")
        plt.close('all')
        return None

def create_video_statistics_chart(emotion_counts):
    """
    Create pie chart and bar chart for video statistics
    
    Args:
        emotion_counts: pandas Series with emotion counts
        
    Returns:
        PIL Image of the charts
    """
    colors = ['#e74c3c', '#9b59b6', '#3498db', '#2ecc71', 
              '#95a5a6', '#f39c12', '#1abc9c']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Pie chart
    ax1.pie(emotion_counts.values, 
           labels=emotion_counts.index, 
           autopct='%1.1f%%',
           colors=colors[: len(emotion_counts)], 
           startangle=90,
           textprops={'fontweight': 'bold', 'fontsize': 11})
    ax1.set_title('Emotion Distribution', fontweight='bold', fontsize=14)
    
    # Bar chart
    bars = ax2.barh(emotion_counts.index, emotion_counts.values, 
                    color=colors[:len(emotion_counts)])
    ax2.set_xlabel('Frame Count', fontweight='bold', fontsize=12)
    ax2.set_title('Emotion Frequency', fontweight='bold', fontsize=14)
    ax2.grid(axis='x', alpha=0.3, linestyle='--')
    
    # Add count labels
    for bar in bars:
        width = bar. get_width()
        ax2.text(width + max(emotion_counts.values)*0.01, 
                bar.get_y() + bar.get_height()/2, 
                f'{int(width)}', 
                va='center', fontweight='bold')
    
    plt.tight_layout()
    
    # Convert to PIL Image
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    chart_img = Image.open(buf)
    plt.close()
    
    return chart_img

def format_result_text(emotion, confidence, num_faces, top_emotions=None):
    """
    Format result text in Markdown
    
    Args:
        emotion: Detected emotion
        confidence:  Confidence score
        num_faces: Number of faces detected
        top_emotions: Optional list of (emotion, probability) tuples
        
    Returns:
        Formatted markdown string
    """
    text = f"""
## 🎭 Detection Results

**Detected Emotion:** {emotion. upper()}  
**Confidence:** {confidence*100:.1f}%  
**Faces Detected:** {num_faces}
"""
    
    if top_emotions:
        text += "\n### 📊 Top Emotions:\n"
        for emo, prob in top_emotions: 
            bar = "█" * int(prob * 20)
            text += f"- **{emo}:** {bar} {prob*100:.1f}%\n"
    
    return text

def format_video_result_text(frame_count, emotion_timeline, emotion_counts):
    """
    Format video processing result text
    
    Args: 
        frame_count: Total frames processed
        emotion_timeline: List of emotion detections
        emotion_counts: pandas Series with emotion counts
        
    Returns:
        Formatted markdown string
    """
    if len(emotion_timeline) == 0:
        return "⚠️ No emotions detected in video"
    
    dominant_emotion = emotion_counts.index[0]
    avg_confidence = np.mean([e['confidence'] for e in emotion_timeline]) * 100
    
    text = f"""
## ✅ Video Processing Complete! 

### 📊 Overall Statistics: 
- **Total Frames:** {frame_count}
- **Frames with Emotions:** {len(emotion_timeline)}
- **Dominant Emotion:** **{dominant_emotion.upper()}**
- **Average Confidence:** {avg_confidence:.1f}%

### 🎯 Emotion Breakdown:
"""
    
    for emo, count in emotion_counts.items():
        percentage = (count / len(emotion_timeline)) * 100
        bar = "█" * int(percentage / 2)
        text += f"- **{emo. capitalize()}:** {bar} {count} frames ({percentage:.1f}%)\n"
    
    return text