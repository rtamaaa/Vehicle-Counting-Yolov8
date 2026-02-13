"""
Vehicle Counter System v2.0

A vehicle detection, tracking, and counting system using YOLOv8
with Flask web interface and MySQL database.

Features:
- Multi-source input (local files, YouTube, CCTV/RTSP streams, webcam)  
- YOLOv8 detection with custom model (yolov8m.pt)
- Dynamic class loading from data.yaml
- Line crossing detection with direction tracking
- Web dashboard with ApexCharts
- MySQL database (hitung_kendaraan)
- Excel export functionality
- Settings management

Usage:
    # Via command line
    python app.py
    
    # Via module
    from vehicle_counter.web.flask_app import app_instance
    app_instance.run()
"""

__version__ = "2.0.0"
__author__ = "Vehicle Counter Team"

# Core imports
from .core.detector import VehicleDetector
from .core.counter import VehicleCounter
from .database.models import VehicleCount, DetectionLog
from .database.repository import VehicleRepository

__all__ = [
    'VehicleDetector',
    'VehicleCounter', 
    'VehicleCount',
    'DetectionLog',
    'VehicleRepository'
]
