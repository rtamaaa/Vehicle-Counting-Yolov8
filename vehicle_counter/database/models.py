"""
Database Models for Vehicle Counter System
Database: hitung_kendaraan
"""

import json
from datetime import datetime
from typing import Dict, Any, Optional
from werkzeug.security import generate_password_hash, check_password_hash

from .db import db


class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class VehicleCount(db.Model):
    """
    Aggregated vehicle counts per minute.
    This is the main table for storing counting results.
    """
    __tablename__ = 'vehicle_counts'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    source = db.Column(db.String(255), nullable=True)
    total_count = db.Column(db.Integer, nullable=False, default=0)
    count_up = db.Column(db.Integer, nullable=False, default=0)
    count_down = db.Column(db.Integer, nullable=False, default=0)
    details = db.Column(db.JSON, nullable=False)
    
    def __init__(self, total_count: int, count_up: int, count_down: int, 
                 details: Dict[str, Any], source: Optional[str] = None):
        self.total_count = total_count
        self.count_up = count_up
        self.count_down = count_down
        self.details = details
        self.source = source
    
    @property
    def details_dict(self) -> Dict[str, Any]:
        if isinstance(self.details, str):
            return json.loads(self.details)
        return self.details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'source': self.source,
            'total_count': self.total_count,
            'count_up': self.count_up,
            'count_down': self.count_down,
            'details': self.details_dict
        }


class Detection(db.Model):
    """Detection records from YOLOv8"""
    __tablename__ = 'detections'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    frame_number = db.Column(db.Integer, nullable=False)
    track_id = db.Column(db.Integer, nullable=True)
    vehicle_class = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    bbox_x1 = db.Column(db.Float, nullable=False)
    bbox_y1 = db.Column(db.Float, nullable=False)
    bbox_x2 = db.Column(db.Float, nullable=False)
    bbox_y2 = db.Column(db.Float, nullable=False)
    source = db.Column(db.String(255), nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'frame_number': self.frame_number,
            'track_id': self.track_id,
            'vehicle_class': self.vehicle_class,
            'confidence': self.confidence,
            'bbox': [self.bbox_x1, self.bbox_y1, self.bbox_x2, self.bbox_y2],
            'source': self.source
        }


class DetectionLog(db.Model):
    """Individual detection log for debugging purposes"""
    __tablename__ = 'detection_log'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    track_id = db.Column(db.Integer, nullable=True)
    vehicle_class = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    direction = db.Column(db.String(10), nullable=True)
    bbox_x1 = db.Column(db.Integer, nullable=False)
    bbox_y1 = db.Column(db.Integer, nullable=False)
    bbox_x2 = db.Column(db.Integer, nullable=False)
    bbox_y2 = db.Column(db.Integer, nullable=False)
    source = db.Column(db.String(255), nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'track_id': self.track_id,
            'vehicle_class': self.vehicle_class,
            'confidence': self.confidence,
            'direction': self.direction,
            'bbox': [self.bbox_x1, self.bbox_y1, self.bbox_x2, self.bbox_y2],
            'source': self.source
        }


class AppSettings(db.Model):
    """Application settings stored in database"""
    __tablename__ = 'settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.Text, nullable=True)
    description = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @classmethod
    def get(cls, key: str, default: str = None) -> Optional[str]:
        """Get a setting value by key"""
        setting = cls.query.filter_by(setting_key=key).first()
        return setting.setting_value if setting else default
    
    @classmethod
    def set(cls, key: str, value: str, description: str = None):
        """Set a setting value"""
        setting = cls.query.filter_by(setting_key=key).first()
        if setting:
            setting.setting_value = value
            if description:
                setting.description = description
        else:
            setting = cls(setting_key=key, setting_value=value, description=description)
            db.session.add(setting)
        db.session.commit()
