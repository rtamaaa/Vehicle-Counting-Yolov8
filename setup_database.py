#!/usr/bin/env python
"""
Setup database untuk Vehicle Counter System
Usage: python setup_database.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Load environment
load_dotenv(project_root / '.env')

from vehicle_counter.web.flask_app import app_instance
from vehicle_counter.database.db import db, init_db
from vehicle_counter.database.models import User, VehicleCount, DetectionLog, AppSettings
from werkzeug.security import generate_password_hash


def setup_database():
    """Initialize database schema"""
    print("=" * 60)
    print("🚗 Vehicle Counter - Database Setup")
    print("=" * 60)
    
    with app_instance.app.app_context():
        try:
            # Create all tables
            print("\n📦 Creating database tables...")
            db.create_all()
            print("✅ Database tables created successfully")
            
            # Check if admin user exists
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                print("\n👤 Creating default admin user...")
                admin = User(
                    username='admin',
                    email='admin@example.com',
                    password_hash=generate_password_hash('admin123'),
                    is_admin=True
                )
                db.session.add(admin)
                db.session.commit()
                print("✅ Admin user created (username: admin, password: admin123)")
            else:
                print("✅ Admin user already exists")
            
            # Initialize settings if needed
            print("\n⚙️  Initializing default settings...")
            AppSettings.set('line_position', '0.5', 'Position of counting line (0.0-1.0)')
            AppSettings.set('confidence_threshold', '0.5', 'Confidence threshold for detection')
            AppSettings.set('save_interval', '60', 'Interval to save counts to database (seconds)')
            print("✅ Default settings initialized")
            
            print("\n" + "=" * 60)
            print("🎉 Database setup completed successfully!")
            print("=" * 60)
            print("\n🌐 Start the application with: python app.py")
            print("📊 Dashboard: http://localhost:5000/dashboard")
            print("🎥 Counting: http://localhost:5000/count")
            
        except Exception as e:
            print(f"\n❌ Error setting up database: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)


if __name__ == '__main__':
    setup_database()
