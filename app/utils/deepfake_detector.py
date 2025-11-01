import numpy as np
import cv2
import tensorflow as tf
from tensorflow import keras
import os
from datetime import datetime
import time

class DeepfakeDetector:
    """
    Deepfake Detection using CNN-based model.
    For production, this would use a pretrained model.
    Here we create a simple mock model for demonstration.
    """
    
    def __init__(self):
        self.model = None
        self.input_size = (224, 224)
        self.load_model()
    
    def load_model(self):
        """Load or create a deepfake detection model"""
        model_path = 'app/models/deepfake_model.h5'
        
        if os.path.exists(model_path):
            try:
                self.model = keras.models.load_model(model_path)
                print("Loaded pretrained model")
            except:
                self.model = self._create_mock_model(model_path)
        else:
            self.model = self._create_mock_model(model_path)
    
    def _create_mock_model(self, model_path):
        """
        Create a simple CNN model for demonstration.
        In production, use a pretrained EfficientNet or similar.
        """
        model = keras.Sequential([
            keras.layers.Input(shape=(*self.input_size, 3)),
            keras.layers.Conv2D(32, 3, activation='relu'),
            keras.layers.MaxPooling2D(),
            keras.layers.Conv2D(64, 3, activation='relu'),
            keras.layers.MaxPooling2D(),
            keras.layers.Conv2D(128, 3, activation='relu'),
            keras.layers.MaxPooling2D(),
            keras.layers.GlobalAveragePooling2D(),
            keras.layers.Dense(64, activation='relu'),
            keras.layers.Dropout(0.5),
            keras.layers.Dense(2, activation='softmax')  # [real, fake]
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        # Save model for reuse
        os.makedirs('app/models', exist_ok=True)
        model.save(model_path)
        
        return model
    
    def preprocess_frame(self, frame):
        """Preprocess a single frame for prediction"""
        # Resize to model input size
        frame_resized = cv2.resize(frame, self.input_size)
        # Normalize to [0, 1]
        frame_normalized = frame_resized.astype(np.float32) / 255.0
        # Add batch dimension
        frame_batch = np.expand_dims(frame_normalized, axis=0)
        return frame_batch
    
    def detect_frame(self, frame):
        """Detect deepfake in a single frame"""
        preprocessed = self.preprocess_frame(frame)
        prediction = self.model.predict(preprocessed, verbose=0)[0]
        
        confidence_real = float(prediction[0])
        confidence_fake = float(prediction[1])
        is_deepfake = confidence_fake > 0.5
        
        return {
            'confidence_real': confidence_real,
            'confidence_fake': confidence_fake,
            'is_deepfake': is_deepfake
        }
    
    def detect_image(self, image_path):
        """Detect deepfake in an image file"""
        start_time = time.time()
        
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Could not read image file")
        
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Detect
        result = self.detect_frame(image_rgb)
        result['processing_time'] = time.time() - start_time
        result['file_type'] = 'image'
        
        return result
    
    def detect_video(self, video_path, sample_frames=10):
        """Detect deepfake in a video file by sampling frames"""
        start_time = time.time()
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError("Could not open video file")
        
        # Get total frames
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Sample frames uniformly
        frame_indices = np.linspace(0, total_frames - 1, min(sample_frames, total_frames), dtype=int)
        
        confidences_real = []
        confidences_fake = []
        
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if not ret:
                continue
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect
            result = self.detect_frame(frame_rgb)
            confidences_real.append(result['confidence_real'])
            confidences_fake.append(result['confidence_fake'])
        
        cap.release()
        
        # Average results
        avg_real = np.mean(confidences_real) if confidences_real else 0.5
        avg_fake = np.mean(confidences_fake) if confidences_fake else 0.5
        
        processing_time = time.time() - start_time
        
        return {
            'confidence_real': float(avg_real),
            'confidence_fake': float(avg_fake),
            'is_deepfake': avg_fake > 0.5,
            'processing_time': processing_time,
            'file_type': 'video',
            'frames_analyzed': len(confidences_real),
            'total_frames': total_frames,
            'fps': fps
        }

# Global detector instance
detector = DeepfakeDetector()

