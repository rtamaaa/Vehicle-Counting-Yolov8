"""
Database layer for vehicle counting system
"""

from .db import db, init_db
from .models import VehicleCount, DetectionLog, User, AppSettings
from .repository import VehicleRepository

__all__ = [
    "db",
    "init_db", 
    "VehicleCount",
    "DetectionLog",
    "User",
    "AppSettings",
    "VehicleRepository"
]
