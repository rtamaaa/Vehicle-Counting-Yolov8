"""
Core vehicle detection and counting modules
"""

from .detector import VehicleDetector
from .counter import VehicleCounter

__all__ = [
    "VehicleDetector",
    "VehicleCounter"
]