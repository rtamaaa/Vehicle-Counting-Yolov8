"""
Flask Web Application for Vehicle Counter System
Main web interface with video processing and dashboard.
"""

import os
import cv2
import time
from datetime import datetime, date
from pathlib import Path
from flask import Flask, render_template, jsonify, Response, request, session, redirect, url_for, send_file
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv

from ..core.detector import VehicleDetector
from ..core.counter import VehicleCounter
from ..database.db import db, init_db
from ..database.repository import VehicleRepository
from ..database.models import User


class VideoSource:
    """Handles different video input sources"""
    
    def __init__(self):
        self.cap = None
        self.source = None
        self.source_type = None  # 'file', 'youtube', 'cctv', 'camera'
    
    def load_file(self, path: str) -> bool:
        """Load video from file"""
        self.release()
        self.cap = cv2.VideoCapture(str(path))
        if self.cap.isOpened():
            self.source = str(path)
            self.source_type = 'file'
            return True
        return False
    
    def load_camera(self, camera_id: int = 0) -> bool:
        """Load from webcam"""
        self.release()
        self.cap = cv2.VideoCapture(camera_id)
        if self.cap.isOpened():
            self.source = f'camera:{camera_id}'
            self.source_type = 'camera'
            return True
        return False
    
    def load_cctv(self, url: str) -> bool:
        """Load from CCTV/RTSP stream"""
        self.release()
        self.cap = cv2.VideoCapture(url)
        if self.cap.isOpened():
            self.source = url
            self.source_type = 'cctv'
            return True
        return False
    
    def load_youtube(self, url: str) -> bool:
        """Load from YouTube URL"""
        self.release()
        try:
            import yt_dlp
            ydl_opts = {
                'format': 'best[ext=mp4][height<=720]',
                'quiet': True,
                'no_warnings': True
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                stream_url = None
                
                # Try different ways to get stream URL
                if 'url' in info:
                    stream_url = info['url']
                elif 'formats' in info and len(info['formats']) > 0:
                    stream_url = info['formats'][0].get('url')
                
                if not stream_url:
                    print(f"⚠️  No stream URL found")
                    return False
            
            self.cap = cv2.VideoCapture(stream_url)
            if self.cap.isOpened():
                self.source = url
                self.source_type = 'youtube'
                print(f"✅ YouTube loaded: {url[:50]}...")
                return True
            else:
                print(f"❌ Failed to open video stream")
        except Exception as e:
            print(f"❌ YouTube error: {e}")
        return False
    
    def read(self):
        """Read frame from source"""
        if self.cap and self.cap.isOpened():
            return self.cap.read()
        return False, None
    
    def release(self):
        """Release video source"""
        if self.cap:
            self.cap.release()
            self.cap = None
        self.source = None
        self.source_type = None
    
    def is_opened(self) -> bool:
        return self.cap is not None and self.cap.isOpened()


class VehicleCounterApp:
    """Main Flask application for vehicle counting"""
    
    def __init__(self):
        # Load environment
        self.base_dir = Path(__file__).parent.parent.parent
        load_dotenv(self.base_dir / '.env')
        
        # Initialize Flask
        self.app = Flask(
            __name__,
            template_folder=str(self.base_dir / 'templates'),
            static_folder=str(self.base_dir / 'static')
        )
        
        # Configure app
        self._configure_app()
        
        # Initialize database
        db.init_app(self.app)
        with self.app.app_context():
            init_db()
        
        # Initialize components
        self.video = VideoSource()
        self.detector = None
        self.counter = VehicleCounter(
            line_position=float(os.getenv('LINE_POSITION', '0.5')),
            save_interval=int(os.getenv('SAVE_INTERVAL', '60'))
        )
        self.repository = VehicleRepository()
        
        # Processing state
        self.is_processing = False
        
        # Register routes
        self._register_routes()
        
        # Setup login required decorator
        self._setup_session()
        
        print("🚗 Vehicle Counter App initialized")
    
    def _setup_session(self):
        """Setup session configuration"""
        self.app.config['SESSION_COOKIE_SECURE'] = False  # Set True in production with HTTPS
        self.app.config['SESSION_COOKIE_HTTPONLY'] = True
        self.app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'
        self.app.config['PERMANENT_SESSION_LIFETIME'] = 86400  # 24 hours
    
    def _login_required(self, f):
        """Decorator to require login for route"""
        from functools import wraps
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    
    def _configure_app(self):
        """Configure Flask settings"""
        db_url = os.getenv('DATABASE_URL', 'mysql+pymysql://root:@localhost/hitung_kendaraan')
        
        self.app.config.update({
            'SQLALCHEMY_DATABASE_URI': db_url,
            'SQLALCHEMY_TRACK_MODIFICATIONS': False,
            'SECRET_KEY': os.getenv('SECRET_KEY', 'dev-secret-key'),
            'MAX_CONTENT_LENGTH': 2 * 1024 * 1024 * 1024,  # 2GB
            'UPLOAD_FOLDER': str(self.base_dir / 'uploads')
        })
        
        # Ensure upload folder exists
        os.makedirs(self.app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    def _init_detector(self):
        """Initialize detector lazily with confidence from database"""
        if self.detector is None:
            # Get confidence from database settings if available
            from ..database.models import AppSettings
            
            conf = float(os.getenv('CONFIDENCE_THRESHOLD', '0.35'))
            try:
                with self.app.app_context():
                    db_conf = AppSettings.get('confidence_threshold')
                    if db_conf:
                        conf = float(db_conf)
            except:
                pass  # Use default from env
            
            self.detector = VehicleDetector(
                model_path=os.getenv('MODEL_PATH', 'models/best.pt'),
                data_yaml_path=os.getenv('DATA_YAML_PATH', 'config/data.yaml'),
                confidence=conf,
                device=os.getenv('DEVICE', 'cpu')
            )
    
    def _register_routes(self):
        """Register all routes"""
        
        # ==================== Authentication Routes ====================
        
        @self.app.route('/login', methods=['GET', 'POST'])
        def login():
            """Login route"""
            if request.method == 'POST':
                username = request.form.get('username', '')
                password = request.form.get('password', '')
                
                try:
                    with self.app.app_context():
                        user = User.query.filter_by(username=username).first()
                        
                        if user and user.is_active:
                            # Check password (need to hash password during user creation)
                            if check_password_hash(user.password_hash, password):
                                session['user_id'] = user.id
                                session['username'] = user.username
                                session['is_admin'] = user.is_admin
                                
                                # Update last login
                                user.last_login = datetime.utcnow()
                                db.session.commit()
                                
                                return redirect(url_for('count_page'))
                        
                        return render_template('auth/login.html', 
                            error='Invalid username or password'), 401
                except Exception as e:
                    print(f"❌ Login error: {e}")
                    return render_template('auth/login.html', 
                        error='Login failed. Please try again'), 500
            
            return render_template('auth/login.html')
        
        @self.app.route('/logout')
        def logout():
            """Logout route"""
            session.clear()
            return redirect(url_for('login'))
        
        # ==================== Main Routes ====================
        
        @self.app.route('/')
        def index():
            """Redirect to count page if logged in, otherwise login"""
            if 'user_id' not in session:
                return redirect(url_for('login'))
            return redirect(url_for('count_page'))
        
        @self.app.route('/count')
        def count_page():
            """Main counting page"""
            if 'user_id' not in session:
                return redirect(url_for('login'))
            classes = []
            if self.detector:
                classes = self.detector.get_all_classes()
            return render_template('count.html',
                current_source=self.video.source,
                source_type=self.video.source_type,
                classes=classes,
                counts=self.counter.get_counts()
            )
        
        @self.app.route('/count', methods=['POST'])
        def count_post():
            """Handle video source selection"""
            error = None
            success = None
            
            try:
                # Initialize detector if needed
                self._init_detector()
                
                # Reset counter when switching sources
                self.counter.reset()
                
                # Handle different input types
                if 'video' in request.files and request.files['video'].filename:
                    file = request.files['video']
                    filename = secure_filename(file.filename)
                    
                    # Validate file extension
                    allowed_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm'}
                    file_ext = Path(filename).suffix.lower()
                    if file_ext not in allowed_extensions:
                        error = f"File type '{file_ext}' not allowed. Allowed: {', '.join(allowed_extensions)}"
                    else:
                        # Validate file size (max 500MB)
                        max_size = 500 * 1024 * 1024
                        file.seek(0, 2)  # Seek to end
                        file_size = file.tell()
                        file.seek(0)  # Seek back to start
                        
                        if file_size > max_size:
                            error = f"File size ({file_size / 1024 / 1024:.1f}MB) exceeds maximum (500MB)"
                        elif file_size == 0:
                            error = "File is empty"
                        else:
                            filepath = Path(self.app.config['UPLOAD_FOLDER']) / filename
                            file.save(filepath)
                            
                            if self.video.load_file(filepath):
                                success = f"Video '{filename}' loaded successfully"
                            else:
                                error = "Failed to load video file"
                
                elif request.form.get('youtube'):
                    url = request.form['youtube'].strip()
                    if self.video.load_youtube(url):
                        success = "YouTube video loaded"
                    else:
                        error = "Failed to load YouTube video"
                
                elif request.form.get('cctv_url'):
                    url = request.form['cctv_url'].strip()
                    if self.video.load_cctv(url):
                        success = "CCTV stream connected"
                    else:
                        error = "Failed to connect to CCTV"
                
                elif request.form.get('camera'):
                    cam_id = int(request.form.get('camera', 0))
                    if self.video.load_camera(cam_id):
                        success = f"Camera {cam_id} connected"
                    else:
                        error = "Failed to open camera"
                
                else:
                    error = "Please select a video source"
            
            except Exception as e:
                error = str(e)
            
            return render_template('count.html',
                current_source=self.video.source,
                source_type=self.video.source_type,
                classes=self.detector.get_all_classes() if self.detector else [],
                counts=self.counter.get_counts(),
                error=error,
                success=success
            )
        
        @self.app.route('/video_feed')
        def video_feed():
            """Video streaming endpoint"""
            if not self.video.is_opened():
                return Response("No video source", status=400)
            return Response(
                self._generate_frames(),
                mimetype='multipart/x-mixed-replace; boundary=frame'
            )
        
        @self.app.route('/api/counts')
        @self._login_required
        def api_counts():
            """Get current counts"""
            return jsonify(self.counter.get_counts())
        
        @self.app.route('/api/totals')
        @self._login_required
        def api_totals():
            """Get total counts"""
            return jsonify(self.counter.get_totals())
        
        @self.app.route('/api/stop', methods=['POST'])
        @self._login_required
        def api_stop():
            """Stop video processing"""
            self._save_counts()
            self.video.release()
            self.counter.reset()
            return jsonify({'success': True, 'message': 'Stopped'})
        
        @self.app.route('/api/reset', methods=['POST'])
        @self._login_required
        def api_reset():
            """Reset counter"""
            self._save_counts()
            self.counter.reset()
            return jsonify({'success': True, 'message': 'Counter reset'})
        
        @self.app.route('/dashboard')
        def dashboard():
            """Dashboard page"""
            if 'user_id' not in session:
                return redirect(url_for('login'))
            with self.app.app_context():
                stats = self.repository.get_today_counts()
                hourly = self.repository.get_hourly_summary()
                daily = self.repository.get_daily_summary(7)
                distribution = self.repository.get_class_distribution()
            
            return render_template('dashboard.html',
                stats=stats,
                hourly=hourly,
                daily=daily,
                distribution=distribution
            )
        
        @self.app.route('/api/dashboard/stats')
        @self._login_required
        def api_dashboard_stats():
            """Dashboard statistics API"""
            with self.app.app_context():
                return jsonify({
                    'today': self.repository.get_today_counts(),
                    'hourly': self.repository.get_hourly_summary(),
                    'daily': self.repository.get_daily_summary(7),
                    'distribution': self.repository.get_class_distribution()
                })
        
        @self.app.route('/export/excel')
        @self._login_required
        def export_excel():
            """Export data to Excel"""
            try:
                import pandas as pd
                from io import BytesIO
                
                with self.app.app_context():
                    today = date.today()
                    data = self.repository.get_counts_by_date(today)
                
                # Create DataFrame
                records = data.get('records', [])
                if not records:
                    return jsonify({'error': 'No data to export'}), 404
                
                df = pd.DataFrame(records)
                
                # Create Excel file
                output = BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='Vehicle Counts')
                
                output.seek(0)
                filename = f"vehicle_counts_{today.isoformat()}.xlsx"
                
                return send_file(
                    output,
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    as_attachment=True,
                    download_name=filename
                )
            
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/settings', methods=['GET'])
        @self._login_required
        def get_settings():
            """Get current settings"""
            from ..database.models import AppSettings
            
            # Get confidence from database
            confidence = 0.35
            try:
                with self.app.app_context():
                    db_conf = AppSettings.get('confidence_threshold')
                    if db_conf:
                        confidence = float(db_conf)
            except:
                confidence = self.detector.confidence if self.detector else 0.35
            
            return jsonify({
                'line_position': self.counter.line_position,
                'save_interval': self.counter.save_interval,
                'confidence': confidence,
                'source': self.video.source,
                'source_type': self.video.source_type
            })
        
        @self.app.route('/api/settings', methods=['POST'])
        @self._login_required
        def update_settings():
            """Update settings"""
            from ..database.models import AppSettings
            
            data = request.get_json()
            
            if 'line_position' in data:
                self.counter.set_line_position(float(data['line_position']))
                try:
                    with self.app.app_context():
                        AppSettings.set('line_position', str(data['line_position']))
                except:
                    pass
            
            if 'confidence' in data:
                conf = float(data['confidence'])
                # Update detector if initialized
                if self.detector:
                    self.detector.set_confidence(conf)
                # Save to database
                try:
                    with self.app.app_context():
                        AppSettings.set('confidence_threshold', str(conf), 
                                      'Confidence threshold for vehicle detection')
                except:
                    pass
                print(f"⚙️  Updated confidence: {conf}")
            
            return jsonify({'success': True})
        
        @self.app.route('/healthz')
        def health():
            """Health check endpoint"""
            try:
                db.session.execute(db.text('SELECT 1'))
                db_ok = True
            except:
                db_ok = False
            
            return jsonify({
                'status': 'ok' if db_ok else 'degraded',
                'database': db_ok,
                'video_source': self.video.is_opened()
            })
    
    def _generate_frames(self):
        """Generate video frames with detection"""
        self._init_detector()
        
        while True:
            ret, frame = self.video.read()
            if not ret:
                # Loop video files
                if self.video.source_type == 'file' and self.video.cap:
                    self.video.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                break
            
            h, w = frame.shape[:2]
            
            # Detect vehicles
            detections = self.detector.detect(frame, track=True)
            
            # Update counter
            result = self.counter.update(detections, h)
            line_y = result['line_y']
            
            # Draw counting line
            cv2.line(frame, (0, line_y), (w, line_y), (0, 255, 255), 2)
            cv2.putText(frame, "COUNTING LINE", (10, line_y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Draw detections
            for det in detections:
                x1, y1, x2, y2 = det['bbox']
                cls = det['class_name']
                conf = det['confidence']
                track_id = det.get('track_id', '')
                
                # Color based on position relative to line
                cy = det['center'][1]
                color = (0, 255, 0) if cy < line_y else (0, 0, 255)
                
                # Draw box and label
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                label = f"{cls} #{track_id}" if track_id else cls
                cv2.putText(frame, label, (x1, y1 - 5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Draw counts overlay
            totals = self.counter.get_totals()
            cv2.rectangle(frame, (10, 10), (200, 80), (0, 0, 0), -1)
            cv2.putText(frame, f"UP: {totals['up']}", (20, 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"DOWN: {totals['down']}", (20, 65),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Auto-save to database
            if self.counter.should_save():
                self._save_counts()
            
            # Encode and yield frame
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    
    def _save_counts(self):
        """Save pending counts to database"""
        pending = self.counter.get_pending_counts()
        if any(v['up'] + v['down'] > 0 for v in pending.values()):
            with self.app.app_context():
                self.repository.save_counts(pending, self.video.source)
            self.counter.mark_saved()
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the application"""
        print(f"🌐 Starting server at http://{host}:{port}")
        print(f"📊 Dashboard: http://{host}:{port}/dashboard")
        print(f"🎥 Counting: http://{host}:{port}/count")
        self.app.run(host=host, port=port, debug=debug, threaded=True)


# Create app instance
app_instance = VehicleCounterApp()
app = app_instance.app


if __name__ == '__main__':
    app_instance.run(debug=True)
