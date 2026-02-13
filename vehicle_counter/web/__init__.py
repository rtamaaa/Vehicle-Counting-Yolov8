"""
Web interface components
"""

from .flask_app import VehicleCounterApp, app_instance, app

__all__ = [
    "VehicleCounterApp",
    "app_instance",
    "app"
]