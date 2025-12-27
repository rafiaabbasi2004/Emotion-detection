# model.py - Model Definition and Loading
import torch
import torch.nn as nn
from torchvision import models, transforms
import cv2
import numpy as np
import os
import urllib.request

class EmotionResNet34(nn.Module):
    """ResNet-34 model for emotion detection"""
    
    def __init__(self, num_classes=7, dropout=0.5):
        super(EmotionResNet34, self).__init__()
        self.resnet = models.resnet34(weights=None)  # Fixed: use weights instead of pretrained
        
        # Modify first conv layer for grayscale input
        self.resnet.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        
        # Get number of input features
        num_features = self.resnet.fc. in_features
        
        # Custom classifier
        self.resnet.fc = nn.Sequential(
            nn.Dropout(p=dropout),
            nn.Linear(num_features, 512),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(512),
            nn.Dropout(p=dropout/2),
            nn.Linear(512, num_classes)
        )
    
    def forward(self, x):
        return self.resnet(x)

class EmotionDetector:
    """Main emotion detection class"""
    
    def __init__(self, model_path='best_model.pth'):
        print("🔧 Initializing Emotion Detector...")
        
        # Device setup
        self.device = torch. device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"   Device: {self.device}")
        
        # Emotion labels
        self.emotions = ['Angry', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']
        
        # Emotion colors (BGR format for OpenCV)
        self.emotion_colors = {
            'Angry': (0, 0, 255),
            'Disgust': (128, 0, 128),
            'Fear': (255, 0, 255),
            'Happy': (0, 255, 0),
            'Neutral':  (169, 169, 169),
            'Sad': (0, 165, 255),
            'Surprise': (255, 255, 0)
        }
        
        # Load model
        print("   Loading model...")
        self.model = EmotionResNet34(num_classes=7, dropout=0.5).to(self.device)
        
        try:
            checkpoint = torch.load(model_path, map_location=self. device)
            self.model. load_state_dict(checkpoint['model_state_dict'])
            self.model.eval()
            self.model_accuracy = checkpoint. get('val_acc', 0)
            print(f"   ✅ Model loaded!  Accuracy: {self.model_accuracy:.2f}%")
        except Exception as e:
            print(f"   ❌ Error loading model: {e}")
            raise
        
        # Face detector - FIXED
        print("   Loading face detector...")
        
        # Try to find cascade file
        cascade_path = None
        
        # Method 1: Try OpenCV's data folder
        try:
            test_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            if os.path.exists(test_path):
                cascade_path = test_path
        except:
            pass
        
        # Method 2: Check current directory
        if cascade_path is None: 
            local_path = 'haarcascade_frontalface_default. xml'
            if os.path.exists(local_path):
                cascade_path = local_path
        
        # Method 3: Download if not found
        if cascade_path is None:
            print("   Downloading face detector...")
            cascade_path = 'haarcascade_frontalface_default. xml'
            url = 'https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default. xml'
            urllib.request. urlretrieve(url, cascade_path)
            print("   ✅ Downloaded!")
        
        # Load cascade
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        # Verify it loaded
        if self.face_cascade.empty():
            raise Exception("Failed to load face detector!")
        
        print("   ✅ Face detector loaded!")
        
        # Image transform
        self.transform = transforms. Compose([
            transforms. Normalize(mean=[0.5], std=[0.5])
        ])
        
        print("✅ Emotion Detector ready!\n")
    
    def predict_emotion(self, face_img):
        """
        Predict emotion from face image
        
        Args:
            face_img:  Grayscale face image (numpy array)
            
        Returns:  
            emotion (str): Predicted emotion
            confidence (float): Confidence score (0-1)
            probs (np.array): Probability for each emotion
        """
        try:
            # Resize to 224x224
            img = cv2.resize(face_img, (224, 224), interpolation=cv2.INTER_CUBIC)
            img = img.astype('float32') / 255.0
            
            # Convert to tensor
            img_tensor = torch.from_numpy(img).unsqueeze(0).unsqueeze(0).float()
            img_tensor = self.transform(img_tensor).to(self.device)
            
            # Predict
            with torch.no_grad():
                output = self.model(img_tensor)
                probs = torch.softmax(output, dim=1)
                confidence, predicted = torch.max(probs, 1)
            
            emotion = self.emotions[predicted.item()]
            confidence_val = confidence.item()
            probs_array = probs.cpu().numpy()[0]
            
            return emotion, confidence_val, probs_array
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            return "Error", 0.0, np.zeros(7)
    
    def detect_faces(self, image):
        """
        Detect faces in image
        
        Args: 
            image: Color image (BGR format)
            
        Returns: 
            faces:  List of face coordinates [(x, y, w, h), ...]
            gray: Grayscale version of image
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(50, 50)
        )
        return faces, gray
    
    def draw_emotion_overlay(self, image, x, y, w, h, emotion, confidence):
        """
        Draw emotion label and bounding box on image
        
        Args: 
            image: Image to draw on
            x, y, w, h:  Face coordinates
            emotion: Detected emotion
            confidence: Confidence score
        """
        color = self.emotion_colors.get(emotion, (255, 255, 255))
        
        # Draw bounding box
        cv2.rectangle(image, (x, y), (x+w, y+h), color, 3)
        
        # Prepare label text
        label = emotion. upper()
        conf_text = f"{confidence*100:.0f}%"
        
        font = cv2.FONT_HERSHEY_DUPLEX
        font_scale = 1.0
        thickness = 2
        
        # Get text size
        (label_w, label_h), _ = cv2.getTextSize(label, font, font_scale, thickness)
        (conf_w, conf_h), _ = cv2.getTextSize(conf_text, font, 0.7, thickness)
        
        # Draw label background
        bg_width = max(label_w, conf_w) + 20
        bg_height = label_h + conf_h + 30
        
        cv2.rectangle(image, (x, y - bg_height), (x + bg_width, y), color, -1)
        
        # Draw text
        cv2.putText(image, label, (x + 10, y - conf_h - 15), 
                   font, font_scale, (255, 255, 255), thickness)
        cv2.putText(image, conf_text, (x + 10, y - 5), 
                   font, 0.7, (255, 255, 255), thickness)
        
        return image

# Test if this file is run directly
if __name__ == "__main__":
    print("Testing Emotion Detector...")
    detector = EmotionDetector()
    print(f"Emotions: {detector.emotions}")
    print(f"Device: {detector.device}")