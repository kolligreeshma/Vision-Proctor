"""
Object Detection Module
Detects mobile phones and other prohibited objects using YOLOv8
"""

import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Dict
import config
import os


class ObjectDetector:
    def __init__(self):
        """Initialize YOLOv8 object detector"""
        print("Loading YOLOv8 model...")
        
        # Use YOLOv8n (nano) for faster inference
        model_path = os.path.join(config.MODELS_DIR, 'yolov8n.pt')
        
        try:
            self.model = YOLO('yolov8n.pt')  # Will auto-download if not present
            print("YOLOv8 model loaded successfully")
        except Exception as e:
            print(f"Error loading YOLOv8 model: {e}")
            self.model = None
        
        # COCO dataset class names
        self.class_names = [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck', 'boat',
            'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat',
            'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack',
            'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
            'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
            'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple',
            'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake', 'chair',
            'couch', 'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop', 'mouse',
            'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink', 'refrigerator',
            'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush'
        ]
        
        # Find index of 'cell phone' class
        self.phone_class_id = self.class_names.index('cell phone') if 'cell phone' in self.class_names else -1
    
    def detect_phones(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect mobile phones in the frame
        
        Args:
            frame: Input BGR image
            
        Returns:
            List of detected phones with bounding boxes and confidence scores
            Each dict contains: {
                'box': (x, y, w, h),
                'confidence': float,
                'class_name': str
            }
        """
        if self.model is None:
            return []
        
        detections = []
        
        try:
            # Run inference
            results = self.model(frame, verbose=False)
            
            # Process results
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    # Get class ID and confidence
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # Check if it's a cell phone and meets confidence threshold
                    if class_id == self.phone_class_id and confidence >= config.PHONE_DETECTION_CONFIDENCE:
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        
                        x = int(x1)
                        y = int(y1)
                        w = int(x2 - x1)
                        h = int(y2 - y1)
                        
                        detections.append({
                            'box': (x, y, w, h),
                            'confidence': confidence,
                            'class_name': 'cell phone'
                        })
        
        except Exception as e:
            print(f"Error during object detection: {e}")
        
        return detections
    
    def detect_all_objects(self, frame: np.ndarray, confidence_threshold: float = 0.5) -> List[Dict]:
        """
        Detect all objects in the frame (useful for debugging)
        
        Args:
            frame: Input BGR image
            confidence_threshold: Minimum confidence for detection
            
        Returns:
            List of all detected objects
        """
        if self.model is None:
            return []
        
        detections = []
        
        try:
            results = self.model(frame, verbose=False)
            
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    if confidence >= confidence_threshold:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        
                        x = int(x1)
                        y = int(y1)
                        w = int(x2 - x1)
                        h = int(y2 - y1)
                        
                        class_name = self.class_names[class_id] if class_id < len(self.class_names) else 'unknown'
                        
                        detections.append({
                            'box': (x, y, w, h),
                            'confidence': confidence,
                            'class_name': class_name
                        })
        
        except Exception as e:
            print(f"Error during object detection: {e}")
        
        return detections
