"""
Vehicle Counter System - Main Entry Point

Usage:
    python app.py                    # Start web interface
    python -m vehicle_counter.cli    # Use CLI commands
"""

from vehicle_counter.web.flask_app import app_instance


def main():
    """Main entry point for the application"""
    print("=" * 50)
    print("🚗 Vehicle Counter System v2.0.0")
    print("=" * 50)
    print("🌐 Starting web server...")
    print("� Login: http://localhost:5000/login")
    print("🎥 Counting: http://localhost:5000/count")
    print("📊 Dashboard: http://localhost:5000/dashboard")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    print("📝 Default credentials:")
    print("   Username: admin")
    print("   Password: admin123")
    print("-" * 50)
    
    app_instance.run(host="0.0.0.0", port=5000, debug=False)


if __name__ == "__main__":
    main()
