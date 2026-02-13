"""
Database Configuration and Initialization

This module provides database setup and initialization functions
for the Vehicle Counter Framework.
"""

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, text
from typing import Optional

# Global SQLAlchemy instance
db = SQLAlchemy()


def init_db(app=None, database_url: Optional[str] = None):
    """
    Initialize database tables.
    
    Args:
        app: Flask application instance (optional)
        database_url: Database connection URL (optional)
    """
    if app:
        with app.app_context():
            db.create_all()
            print("✅ Database tables created successfully")
    elif database_url:
        # Create tables without Flask app context
        engine = create_engine(database_url)
        db.metadata.create_all(engine)
        print("✅ Database tables created successfully")
    else:
        # Use existing app context
        try:
            db.create_all()
            print("✅ Database tables created successfully")
        except Exception as e:
            print(f"❌ Failed to create database tables: {e}")
            raise


def test_connection(database_url: str) -> bool:
    """
    Test database connection.
    
    Args:
        database_url: Database connection URL
        
    Returns:
        True if connection successful, False otherwise
    """
    try:
        engine = create_engine(database_url)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connection test successful")
        return True
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")
        return False


def drop_all_tables(app=None, database_url: Optional[str] = None):
    """
    Drop all database tables (use with caution!).
    
    Args:
        app: Flask application instance (optional)
        database_url: Database connection URL (optional)
    """
    if app:
        with app.app_context():
            db.drop_all()
            print("⚠️  All database tables dropped")
    elif database_url:
        engine = create_engine(database_url)
        db.metadata.drop_all(engine)
        print("⚠️  All database tables dropped")
    else:
        try:
            db.drop_all()
            print("⚠️  All database tables dropped")
        except Exception as e:
            print(f"❌ Failed to drop tables: {e}")
            raise


def reset_database(app=None, database_url: Optional[str] = None):
    """
    Reset database by dropping and recreating all tables.
    
    Args:
        app: Flask application instance (optional)
        database_url: Database connection URL (optional)
    """
    print("🔄 Resetting database...")
    drop_all_tables(app, database_url)
    init_db(app, database_url)
    print("✅ Database reset completed")
