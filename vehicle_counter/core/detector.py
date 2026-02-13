"""
Vehicle Detector Module using YOLOv8
Uses yolov8n.pt with COCO classes mapped to Indonesian vehicle classes
"""

import os
import yaml
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional
from ultralytics import YOLO


# COCO class mapping to Indonesian vehicle classes
# COCO: 2=car, 3=motorcycle, 5=bus, 7=truck
COCO_TO_VEHICLE = {
    2: 1,    # car -> mobil
    3: 0,    # motorcycle -> motor
    5: 2,    # bus -> bus
    7: 3,    # truck -> truk
}

# Vehicle class IDs to filter (COCO class IDs)
VEHICLE_CLASSES = [2, 3, 5, 7]  # car, motorcycle, bus, truck


class VehicleDetector:
    """
    YOLOv8-based vehicle detector.
    
    Uses yolov8n.pt (COCO pretrained) and maps to Indonesian vehicle classes:
    - motor (0)
    - mobil (1)
    - bus (2)
    - truk (3)
    - lain_lain (4)
    """
    
    def __init__(self, 
                 model_path: str = None, 
                 data_yaml_path: str = None,
                 confidence: float = 0.35,
                 device: str = 'cpu'):
        """
        Initialize detector.
        
        Args:
            model_path: Path to YOLO model file (default: yolov8n.pt)
            data_yaml_path: Path to data.yaml with class names
            confidence: Detection confidence threshold
            device: Device to run inference ('cpu' or 'cuda')
        """
        self.base_dir = Path(__file__).parent.parent.parent
        
        # Model path - use yolov8m for better accuracy
        if model_path is None:
            model_path = os.getenv('MODEL_PATH', 'yolov8m.pt')
        self.model_path = model_path
        
        # Data yaml path for output classes
        if data_yaml_path is None:
            data_yaml_path = os.getenv('DATA_YAML_PATH', 'config/data.yaml')
        self.data_yaml_path = self.base_dir / data_yaml_path
        
        self.confidence = confidence
        self.device = device
        
        # Load output classes from data.yaml (Indonesian names)
        self.classes = self._load_classes()
        
        # Load model
        self.model = self._load_model()
        
        print(f"🤖 Detector initialized")
        print(f"   Model: {self.model_path}")
        print(f"   Output Classes: {list(self.classes.values())}")
        print(f"   Confidence: {self.confidence}")
        print(f"   Device: {self.device}")
    
    def _load_classes(self) -> Dict[int, str]:
        """Load output class names from data.yaml"""
        classes = {}
        
        if self.data_yaml_path.exists():
            try:
                with open(self.data_yaml_path, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                
                names = data.get('names', [])
                
                # Handle both list and dict formats
                if isinstance(names, list):
                    classes = {i: name for i, name in enumerate(names)}
                elif isinstance(names, dict):
                    classes = {int(k): v for k, v in names.items()}
                
                print(f"✅ Loaded {len(classes)} classes from {self.data_yaml_path.name}")
                
            except Exception as e:
                print(f"⚠️  Error loading data.yaml: {e}")
        
        # Fallback to vehicle classes if no data.yaml
        if not classes:
            classes = {
                0: 'motor',
                1: 'mobil', 
                2: 'bus',
                3: 'truk',
                4: 'lain_lain'
            }
            print("ℹ️  Using default classes")
        
        return classes
    
    def _load_model(self) -> YOLO:
        """Load YOLO model - uses yolov8n for better detection"""
        try:
            # Check if it's a path or model name
            model_file = Path(self.model_path)
            
            # If full path exists, use it
            if model_file.exists():
                model = YOLO(str(model_file))
                print(f"✅ Model loaded: {model_file.name}")
                return model
            
            # Check in base directory
            base_model = self.base_dir / self.model_path
            if base_model.exists():
                model = YOLO(str(base_model))
                print(f"✅ Model loaded: {base_model.name}")
                return model
            
            # Check in models folder
            models_path = self.base_dir / 'models' / self.model_path
            if models_path.exists():
                model = YOLO(str(models_path))
                print(f"✅ Model loaded: {models_path.name}")
                return model
            
            # Try direct load (will download if standard model name)
            print(f"📥 Loading model: {self.model_path}")
            model = YOLO(self.model_path)
            print(f"✅ Model loaded: {self.model_path}")
            return model
            
        except Exception as e:
            raise RuntimeError(f"Failed to load model: {e}")
    
    def detect(self, frame: np.ndarray, track: bool = True) -> List[Dict[str, Any]]:
        """
        Detect vehicles in frame.
        
        Args:
            frame: Input frame (BGR numpy array)
            track: Whether to use tracking (persistent IDs)
        
        Returns:
            List of detections with bounding boxes, classes, and track IDs
        """
        if frame is None or frame.size == 0:
            return []
        
        try:
            # Run detection with or without tracking
            # Only detect vehicle classes (COCO: 2=car, 3=motorcycle, 5=bus, 7=truck)
            if track:
                results = self.model.track(
                    frame,
                    persist=True,
                    conf=self.confidence,
                    device=self.device,
                    verbose=False,
                    iou=0.45,
                    classes=VEHICLE_CLASSES  # Filter only vehicles
                )
            else:
                results = self.model(
                    frame,
                    conf=self.confidence,
                    device=self.device,
                    verbose=False,
                    iou=0.45,
                    classes=VEHICLE_CLASSES  # Filter only vehicles
                )
            
            detections = []
            
            if results and len(results) > 0:
                result = results[0]
                
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes
                    
                    for i in range(len(boxes)):
                        x1, y1, x2, y2 = map(int, boxes.xyxy[i].tolist())
                        conf = float(boxes.conf[i])
                        coco_cls_id = int(boxes.cls[i])  # COCO class ID
                        
                        width = x2 - x1
                        height = y2 - y1
                        
                        # Skip very small boxes
                        if width < 20 or height < 20:
                            continue
                        
                        # Map COCO class to our vehicle class
                        if coco_cls_id in COCO_TO_VEHICLE:
                            mapped_cls_id = COCO_TO_VEHICLE[coco_cls_id]
                        else:
                            # Unknown vehicle, map to lain_lain
                            mapped_cls_id = 4
                        
                        # Get track ID if available
                        track_id = None
                        if boxes.id is not None:
                            track_id = int(boxes.id[i])
                        
                        # Get class name from our classes
                        class_name = self.classes.get(mapped_cls_id, 'lain_lain')
                        
                        detections.append({
                            'bbox': [x1, y1, x2, y2],
                            'confidence': conf,
                            'class_id': mapped_cls_id,
                            'class_name': class_name,
                            'track_id': track_id,
                            'center': ((x1 + x2) // 2, (y1 + y2) // 2)
                        })
            
            return detections
            
        except Exception as e:
            print(f"❌ Detection error: {e}")
            return []
    
    def get_class_name(self, class_id: int) -> str:
        """Get class name from ID"""
        return self.classes.get(class_id, f'Class_{class_id}')
    
    def get_all_classes(self) -> List[str]:
        """Get list of all class names"""
        return list(self.classes.values())
    
    def set_confidence(self, confidence: float):
        """Update confidence threshold"""
        self.confidence = max(0.0, min(1.0, confidence))
    
    def __repr__(self):
        return f"VehicleDetector(model={self.model_path.name}, classes={len(self.classes)})"
