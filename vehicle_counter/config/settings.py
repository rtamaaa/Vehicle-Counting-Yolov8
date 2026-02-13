"""
Configuration management for Vehicle Counter Framework
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class DetectionConfig:
    """Configuration for vehicle detection"""
    model_path: str = "models/best.pt"
    confidence_threshold: float = 0.6
    device: str = "cpu"  # or "cuda" for GPU
    classes: list = None  # Vehicle classes to detect
    
    def __post_init__(self):
        if self.classes is None:
            # Default vehicle classes for COCO dataset
            self.classes = [2, 3, 5, 7]  # car, motorcycle, bus, truck


@dataclass  
class TrackingConfig:
    """Configuration for vehicle tracking"""
    max_disappeared: int = 30
    max_distance: int = 50
    tracker_type: str = "deepsort"


@dataclass
class CountingConfig:
    """Configuration for counting logic"""
    line_position: float = 0.5  # Counting line position (0.0 to 1.0)
    direction_threshold: int = 10  # Pixels to determine direction
    batch_save_interval: int = 60  # Seconds between database saves


@dataclass
class DatabaseConfig:
    """Configuration for database connection"""
    host: str = "localhost"
    port: int = 3306
    user: str = "root"
    password: str = ""
    database: str = "traffic_db"
    pool_size: Optional[int] = None
    max_overflow: Optional[int] = None
    pool_recycle: Optional[int] = None
    
    @property
    def connection_url(self) -> str:
        # Check if we have an override (e.g., for SQLite)
        if hasattr(self, '_connection_url_override'):
            return self._connection_url_override()
        return f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class WebConfig:
    """Configuration for web interface"""
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False
    secret_key: str = "your-secret-key-here"
    max_upload_size: int = 100 * 1024 * 1024  # 100MB


@dataclass
class StreamConfig:
    """Configuration for incoming video streams"""
    threaded: bool = False
    retry_attempts: int = 3
    retry_delay: float = 2.0  # seconds
    buffer_size: int = 1


class Settings:
    """
    Central configuration manager for the Vehicle Counter Framework
    
    Handles loading configuration from files, environment variables,
    and provides default values.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.detection = DetectionConfig()
        self.tracking = TrackingConfig()
        self.counting = CountingConfig()
        self.database = DatabaseConfig()
        self.web = WebConfig()
        self.stream = StreamConfig()
        
        if config_path:
            self.load_from_file(config_path)
        
        self.load_from_env()
    
    def load_from_file(self, config_path: str):
        """Load configuration from YAML or JSON file"""
        path = Path(config_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix.lower() == '.yaml' or path.suffix.lower() == '.yml':
                config = yaml.safe_load(f)
            elif path.suffix.lower() == '.json':
                config = json.load(f)
            else:
                raise ValueError(f"Unsupported config file format: {path.suffix}")
        
        self._update_from_dict(config)
    
    def load_from_env(self):
        """Load configuration from environment variables"""
        
        # Check for DATABASE_URL first (for SQLite support)
        if os.getenv('DATABASE_URL'):
            database_url = os.getenv('DATABASE_URL')
            # Override the connection_url method for SQLite
            if database_url.startswith('sqlite:'):
                self.database._connection_url_override = lambda: database_url
            else:
                # Parse MySQL URL if needed
                pass
        
        # Database configuration from environment
        if os.getenv('DB_HOST') or os.getenv('MYSQL_HOST'):
            self.database.host = os.getenv('DB_HOST') or os.getenv('MYSQL_HOST')
        if os.getenv('DB_PORT') or os.getenv('MYSQL_PORT'):
            self.database.port = int(os.getenv('DB_PORT') or os.getenv('MYSQL_PORT'))
        if os.getenv('DB_USER') or os.getenv('MYSQL_USER'):
            self.database.user = os.getenv('DB_USER') or os.getenv('MYSQL_USER')
        if os.getenv('DB_PASSWORD') or os.getenv('MYSQL_PASSWORD'):
            self.database.password = os.getenv('DB_PASSWORD') or os.getenv('MYSQL_PASSWORD')
        if os.getenv('DB_NAME') or os.getenv('MYSQL_DATABASE'):
            self.database.database = os.getenv('DB_NAME') or os.getenv('MYSQL_DATABASE')
        if os.getenv('DB_POOL_SIZE'):
            self.database.pool_size = int(os.getenv('DB_POOL_SIZE'))
        if os.getenv('DB_MAX_OVERFLOW'):
            self.database.max_overflow = int(os.getenv('DB_MAX_OVERFLOW'))
        if os.getenv('DB_POOL_RECYCLE'):
            self.database.pool_recycle = int(os.getenv('DB_POOL_RECYCLE'))
        
        # Web configuration from environment
        if os.getenv('WEB_HOST') or os.getenv('FLASK_HOST'):
            self.web.host = os.getenv('WEB_HOST') or os.getenv('FLASK_HOST')
        if os.getenv('WEB_PORT') or os.getenv('FLASK_PORT'):
            self.web.port = int(os.getenv('WEB_PORT') or os.getenv('FLASK_PORT'))
        if os.getenv('SECRET_KEY'):
            self.web.secret_key = os.getenv('SECRET_KEY')
        max_upload = os.getenv('MAX_UPLOAD_SIZE') or os.getenv('WEB_MAX_UPLOAD_SIZE')
        if max_upload:
            try:
                self.web.max_upload_size = self._parse_size(max_upload)
            except ValueError:
                pass
        
        # Detection configuration
        if os.getenv('MODEL_PATH'):
            self.detection.model_path = os.getenv('MODEL_PATH')
        if os.getenv('CONFIDENCE_THRESHOLD'):
            self.detection.confidence_threshold = float(os.getenv('CONFIDENCE_THRESHOLD'))
        if os.getenv('DEVICE'):
            self.detection.device = os.getenv('DEVICE')
        if os.getenv('STREAM_RETRY_ATTEMPTS'):
            self.stream.retry_attempts = int(os.getenv('STREAM_RETRY_ATTEMPTS'))
        if os.getenv('STREAM_RETRY_DELAY'):
            self.stream.retry_delay = float(os.getenv('STREAM_RETRY_DELAY'))
        if os.getenv('STREAM_BUFFER_SIZE'):
            self.stream.buffer_size = int(os.getenv('STREAM_BUFFER_SIZE'))
        if os.getenv('STREAM_THREADED'):
            self.stream.threaded = os.getenv('STREAM_THREADED').lower() in {'1', 'true', 'yes'}
    
    def _update_from_dict(self, config: Dict[str, Any]):
        """Update configuration from dictionary"""
        if 'detection' in config:
            for key, value in config['detection'].items():
                if hasattr(self.detection, key):
                    setattr(self.detection, key, value)
        
        if 'tracking' in config:
            for key, value in config['tracking'].items():
                if hasattr(self.tracking, key):
                    setattr(self.tracking, key, value)
        
        if 'counting' in config:
            for key, value in config['counting'].items():
                if hasattr(self.counting, key):
                    setattr(self.counting, key, value)
        
        if 'database' in config:
            for key, value in config['database'].items():
                if hasattr(self.database, key):
                    setattr(self.database, key, value)
        
        if 'web' in config:
            for key, value in config['web'].items():
                if hasattr(self.web, key):
                    setattr(self.web, key, value)
        
        if 'stream' in config:
            for key, value in config['stream'].items():
                if hasattr(self.stream, key):
                    setattr(self.stream, key, value)
    
    def save_to_file(self, config_path: str):
        """Save current configuration to file"""
        config = {
            'detection': asdict(self.detection),
            'tracking': asdict(self.tracking),
            'counting': asdict(self.counting),
            'database': asdict(self.database),
            'web': asdict(self.web),
            'stream': asdict(self.stream)
        }
        
        path = Path(config_path)
        
        with open(path, 'w', encoding='utf-8') as f:
            if path.suffix.lower() in ['.yaml', '.yml']:
                yaml.dump(config, f, default_flow_style=False, indent=2)
            else:
                json.dump(config, f, indent=2)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary"""
        return {
            'detection': asdict(self.detection),
            'tracking': asdict(self.tracking), 
            'counting': asdict(self.counting),
            'database': asdict(self.database),
            'web': asdict(self.web),
            'stream': asdict(self.stream)
        }

    @staticmethod
    def _parse_size(value: str) -> int:
        """Parse human readable size like '500MB' into bytes."""
        raw = value.strip().lower()
        if raw.endswith('gb'):
            return int(float(raw[:-2].strip()) * 1024 * 1024 * 1024)
        if raw.endswith('g'):
            return int(float(raw[:-1].strip()) * 1024 * 1024 * 1024)
        if raw.endswith('mb'):
            return int(float(raw[:-2].strip()) * 1024 * 1024)
        if raw.endswith('m'):
            return int(float(raw[:-1].strip()) * 1024 * 1024)
        if raw.endswith('kb'):
            return int(float(raw[:-2].strip()) * 1024)
        if raw.endswith('k'):
            return int(float(raw[:-1].strip()) * 1024)
        return int(float(raw))