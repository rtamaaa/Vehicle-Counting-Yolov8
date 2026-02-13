"""
Configuration management for Vehicle Counter Framework
"""

from .settings import Settings, DetectionConfig, TrackingConfig, CountingConfig, DatabaseConfig, WebConfig

__all__ = [
    "Settings",
    "DetectionConfig",
    "TrackingConfig", 
    "CountingConfig",
    "DatabaseConfig",
    "WebConfig"
]