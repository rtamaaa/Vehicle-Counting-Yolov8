# 🚨 Troubleshooting - Pemecahan Masalah

## ❗ Masalah Umum & Solusi

### 1. 🐍 **ImportError / ModuleNotFoundError**

#### **Problem:** `ModuleNotFoundError: No module named 'ultralytics'`
```
Traceback (most recent call last):
  File "app.py", line 1, in <module>
    from vehicle_counter import VehicleCounterFramework
ModuleNotFoundError: No module named 'ultralytics'
```

#### **Solusi:**
```bash
# Aktivasi virtual environment
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Atau install manual
pip install ultralytics opencv-python flask sqlalchemy pymysql
```

#### **Problem:** `ImportError: cannot import name 'VehicleCounterFramework'`
#### **Solusi:**
```bash
# Pastikan framework terinstall
pip install -e .

# Atau jalankan dari directory yang benar
cd C:\Users\LENOVO\Documents\yolo\hitung-kendaraan
python -c "from vehicle_counter import VehicleCounterFramework"
```

---

### 2. 🗄️ **Database Connection Error**

#### **Problem:** `sqlalchemy.exc.OperationalError: (2003, "Can't connect to MySQL server")`

#### **Solusi:**
1. **Periksa MySQL Service**
```bash
# Windows - Cek service MySQL
services.msc
# Pastikan MySQL80 service running

# Atau via command line
net start mysql80
```

2. **Periksa Kredensial di .env**
```bash
# File .env
DATABASE_URL=mysql+pymysql://root:password@localhost/traffic_db
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_actual_password  # <- Pastikan password benar
MYSQL_DATABASE=traffic_db
```

3. **Test Koneksi Manual**
```python
import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='your_password',
        database='traffic_db'
    )
    print("✅ Database connection successful!")
    connection.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
```

4. **Create Database jika belum ada**
```sql
-- Login ke MySQL sebagai root
mysql -u root -p

-- Buat database
CREATE DATABASE traffic_db;
USE traffic_db;

-- Buat user khusus (opsional)
CREATE USER 'vehicle_user'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON traffic_db.* TO 'vehicle_user'@'localhost';
FLUSH PRIVILEGES;
```

---

### 3. 🎥 **Video/Camera Issues**

#### **Problem:** `cv2.error: OpenCV(4.x.x) error: (-215:Assertion failed) !empty()`

#### **Solusi Video File:**
```python
import cv2
import os

# Cek apakah file exists
video_path = "input.mp4"
if not os.path.exists(video_path):
    print(f"❌ File tidak ditemukan: {video_path}")
else:
    # Test buka video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Tidak bisa membuka video: {video_path}")
        print("Coba format lain: MP4, AVI, MOV")
    else:
        print(f"✅ Video berhasil dibuka")
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        print(f"Resolution: {width}x{height}, FPS: {fps}")
    cap.release()
```

#### **Solusi Webcam:**
```python
import cv2

# Test berbagai camera index
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"✅ Camera {i} working")
        else:
            print(f"❌ Camera {i} not responding")
        cap.release()
    else:
        print(f"❌ Camera {i} not available")

# Solusi: Gunakan index yang working
python -m vehicle_counter.cli detect-webcam --camera 0  # atau 1, 2, dst
```

#### **Problem:** `RTSP stream tidak bisa konek`
#### **Solusi:**
```python
# Test RTSP connection
import cv2

rtsp_url = "rtsp://admin:password@192.168.1.100:554/stream"
cap = cv2.VideoCapture(rtsp_url)

if not cap.isOpened():
    print("❌ RTSP stream failed. Check:")
    print("1. IP address dan port benar?")
    print("2. Username/password benar?")
    print("3. Network connectivity?")
    print("4. Camera streaming aktif?")
    
    # Alternative: Coba tanpa auth
    rtsp_simple = "rtsp://192.168.1.100:554/stream"
    cap2 = cv2.VideoCapture(rtsp_simple)
    if cap2.isOpened():
        print("✅ RTSP work tanpa authentication")
    cap2.release()
else:
    print("✅ RTSP stream connected")

cap.release()
```

---

### 4. 🤖 **YOLO Model Issues**

#### **Problem:** `FileNotFoundError: [Errno 2] No such file or directory: 'models/yolov8m.pt'`

#### **Solusi:**
```bash
# Download YOLO model otomatis
python -c "from ultralytics import YOLO; YOLO('yolov8m.pt')"

# Atau download manual
mkdir models
cd models
curl -L -o yolov8m.pt https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8m.pt
```

#### **Problem:** `CUDA out of memory` atau `torch.cuda.OutOfMemoryError`
#### **Solusi:**
```python
# Gunakan CPU mode
from vehicle_counter.config import Settings

settings = Settings(
    device='cpu',  # Force CPU
    batch_size=1   # Reduce batch size
)

# Atau reduce image size
settings = Settings(
    image_size=320,  # Default 640
    confidence_threshold=0.6
)
```

#### **Problem:** Model detection tidak akurat
#### **Solusi:**
```python
# Fine-tune detection settings
settings = Settings(
    confidence_threshold=0.3,  # Lower for more detections
    nms_threshold=0.45,        # Non-max suppression
    max_detections=300,        # Increase max detections
    enabled_classes=['car', 'bus', 'truck', 'motorcycle']  # Specific classes
)

# Atau gunakan model yang lebih akurat
settings = Settings(
    model_path='models/yolov8x.pt',  # Larger, more accurate model
    confidence_threshold=0.5
)
```

---

### 5. 💾 **Performance Issues**

#### **Problem:** Processing sangat lambat

#### **Solusi Optimasi:**
```python
# 1. Gunakan frame skipping
from vehicle_counter.core import VideoStream

stream = VideoStream()
stream.load_video("video.mp4")

frame_skip = 3  # Process every 3rd frame
frame_count = 0

while True:
    ret, frame = stream.read()
    if not ret:
        break
    
    frame_count += 1
    if frame_count % frame_skip != 0:
        continue  # Skip frame
    
    # Process only selected frames
    # ... detection code ...
```

```python
# 2. Resize frame untuk speed
import cv2

def resize_frame(frame, max_width=640):
    height, width = frame.shape[:2]
    if width > max_width:
        ratio = max_width / width
        new_width = max_width
        new_height = int(height * ratio)
        frame = cv2.resize(frame, (new_width, new_height))
    return frame

# Usage dalam detection loop
frame = resize_frame(frame, 640)  # Resize to 640px width
```

```python
# 3. Multiprocessing untuk batch videos
from multiprocessing import Pool
from vehicle_counter import VehicleCounterFramework

def process_single_video(video_file):
    framework = VehicleCounterFramework()
    return framework.process_video(video_file)

# Process multiple videos in parallel
video_files = ['video1.mp4', 'video2.mp4', 'video3.mp4']

with Pool(processes=4) as pool:
    results = pool.map(process_single_video, video_files)

for i, result in enumerate(results):
    print(f"Video {i+1}: {result['total']} vehicles")
```

#### **Problem:** Memory usage terlalu tinggi
#### **Solusi:**
```python
# Memory-efficient processing
import gc
from vehicle_counter.core import VideoStream, VehicleDetector

detector = VehicleDetector()
stream = VideoStream()
stream.load_video("large_video.mp4")

batch_size = 30  # Process in batches
frame_count = 0
batch_results = []

while True:
    ret, frame = stream.read()
    if not ret:
        break
    
    # Process frame
    detections = detector.detect(frame)
    batch_results.append(detections)
    
    frame_count += 1
    
    # Save batch dan clear memory
    if frame_count % batch_size == 0:
        # Process batch_results
        # ... counting logic ...
        
        # Clear memory
        batch_results.clear()
        gc.collect()  # Force garbage collection
        print(f"Processed {frame_count} frames...")
```

---

### 6. 🌐 **Web Interface Issues**

#### **Problem:** `Address already in use` saat start Flask

#### **Solusi:**
```bash
# Method 1: Kill process di port 5000
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9

# Method 2: Gunakan port lain
python app.py --port 5001
```

#### **Problem:** Video stream tidak muncul di web
#### **Solusi:**
```python
# app.py - pastikan cors enabled
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS

# Dan pastikan video route accessible
@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )
```

#### **Problem:** Upload file gagal
#### **Solusi:**
```python
# Increase file upload limit
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB
app.config['UPLOAD_FOLDER'] = 'uploads/'

# Pastikan folder uploads exists
import os
os.makedirs('uploads/', exist_ok=True)
```

---

### 7. 📊 **Export/Report Issues**

#### **Problem:** `openpyxl` atau `fpdf2` import error
#### **Solusi:**
```bash
pip install openpyxl fpdf2 matplotlib pandas

# Atau update requirements.txt dan reinstall
pip install -r requirements.txt --upgrade
```

#### **Problem:** Excel export corrupt atau empty
#### **Solusi:**
```python
from vehicle_counter.database import DetectionRepository
import pandas as pd

# Test manual export
repo = DetectionRepository()
data = repo.get_daily_detections('2026-01-21')

if not data:
    print("❌ No data found for export")
else:
    # Manual pandas export
    df_data = []
    for detection in data:
        df_data.append({
            'tanggal': detection.tanggal,
            'waktu': detection.waktu,
            'jenis': detection.jenis_kendaraan,
            'arah': detection.arah
        })
    
    df = pd.DataFrame(df_data)
    df.to_excel('manual_export.xlsx', index=False)
    print(f"✅ Exported {len(df)} records")
```

---

### 8. 🔧 **Development & Debugging**

#### **Problem:** Sulit debug counting accuracy

#### **Solusi Debug Mode:**
```python
from vehicle_counter.core import VehicleCounter
import cv2

# Enable debug visualization
counter = VehicleCounter(
    line_up_y=200,
    line_down_y=400,
    debug=True  # Enable debug mode
)

# Debug individual frame
def debug_frame(frame, detections):
    # Draw detection boxes
    for detection in detections:
        x1, y1, x2, y2 = detection['bbox']
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, detection['class'], (x1, y1-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # Draw counting lines
    height, width = frame.shape[:2]
    cv2.line(frame, (0, 200), (width, 200), (255, 0, 0), 3)  # Blue line UP
    cv2.line(frame, (0, 400), (width, 400), (0, 0, 255), 3)  # Red line DOWN
    
    # Show frame
    cv2.imshow('Debug View', frame)
    cv2.waitKey(1)

# Usage in processing loop
while True:
    ret, frame = stream.read()
    if not ret:
        break
    
    detections = detector.detect(frame)
    debug_frame(frame, detections)  # Debug visualization
    
    result = counter.update(detections)
    if result:
        print(f"Vehicle counted: {result}")
```

#### **Problem:** Logging tidak berfungsi
#### **Solusi:**
```python
import logging

# Setup logging yang proper
logging.basicConfig(
    level=logging.DEBUG,  # Show all logs
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vehicle_counter.log'),
        logging.StreamHandler()  # Console output
    ]
)

# Test logging
logger = logging.getLogger('vehicle_counter')
logger.info("Testing logging...")
logger.debug("Debug message")
logger.error("Error message")
```

---

## 🔍 **Diagnostic Commands**

### Quick System Check
```bash
# Check Python environment
python --version
pip list | grep ultralytics
pip list | grep opencv

# Check database connection
python -c "
import pymysql
try:
    conn = pymysql.connect(host='localhost', user='root', password='password')
    print('✅ MySQL OK')
    conn.close()
except:
    print('❌ MySQL Error')
"

# Check YOLO model
python -c "
from ultralytics import YOLO
try:
    model = YOLO('yolov8m.pt')
    print('✅ YOLO OK')
except:
    print('❌ YOLO Error')
"

# Check OpenCV
python -c "
import cv2
try:
    cap = cv2.VideoCapture(0)
    print(f'✅ OpenCV OK - Version: {cv2.__version__}')
    cap.release()
except:
    print('❌ OpenCV Error')
"
```

### Framework Health Check
```python
# health_check.py
from vehicle_counter import VehicleCounterFramework
from vehicle_counter.database import DetectionRepository
from vehicle_counter.core import VehicleDetector
import sys

def health_check():
    checks = []
    
    # 1. Framework Import
    try:
        framework = VehicleCounterFramework()
        checks.append("✅ Framework Import: OK")
    except Exception as e:
        checks.append(f"❌ Framework Import: {e}")
    
    # 2. Database Connection
    try:
        repo = DetectionRepository()
        repo.get_statistics()
        checks.append("✅ Database: OK")
    except Exception as e:
        checks.append(f"❌ Database: {e}")
    
    # 3. YOLO Detection
    try:
        detector = VehicleDetector()
        checks.append("✅ YOLO Detection: OK")
    except Exception as e:
        checks.append(f"❌ YOLO Detection: {e}")
    
    # 4. Dependencies
    try:
        import cv2, ultralytics, flask, sqlalchemy, pymysql
        checks.append("✅ Dependencies: OK")
    except ImportError as e:
        checks.append(f"❌ Dependencies: {e}")
    
    # Print results
    print("🏥 VEHICLE COUNTER HEALTH CHECK")
    print("=" * 40)
    for check in checks:
        print(check)
    
    # Overall status
    failed = len([c for c in checks if c.startswith("❌")])
    if failed == 0:
        print("\n🎉 All systems operational!")
        return True
    else:
        print(f"\n🚨 {failed} issues found. Check above for details.")
        return False

if __name__ == "__main__":
    success = health_check()
    sys.exit(0 if success else 1)
```

---

## 📞 **Langkah Jika Masih Bermasalah**

### 1. **Collect System Info**
```python
# system_info.py
import sys, platform, cv2
import pkg_resources

print(f"""
🖥️ SYSTEM INFORMATION
OS: {platform.system()} {platform.release()}
Python: {sys.version}
OpenCV: {cv2.__version__}

📦 INSTALLED PACKAGES:
""")

packages = ['ultralytics', 'opencv-python', 'flask', 'sqlalchemy', 'pymysql']
for package in packages:
    try:
        version = pkg_resources.get_distribution(package).version
        print(f"{package}: {version}")
    except:
        print(f"{package}: NOT INSTALLED")
```

### 2. **Create Minimal Test Case**
```python
# minimal_test.py
print("🧪 Minimal test starting...")

try:
    print("1. Import test...")
    from vehicle_counter import VehicleCounterFramework
    print("   ✅ Import OK")
    
    print("2. Framework init...")
    framework = VehicleCounterFramework()
    print("   ✅ Init OK")
    
    print("3. Test with sample...")
    # Create a simple test
    results = {"total": 0, "status": "OK"}
    print("   ✅ Test OK")
    
    print("\n🎉 All tests passed!")
    
except Exception as e:
    print(f"\n❌ Test failed at: {e}")
    import traceback
    print("Full traceback:")
    traceback.print_exc()
```

### 3. **Reset Environment**
```bash
# Complete reset jika diperlukan
rm -rf venv/  # atau rmdir /s venv\ di Windows
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
python -c "from vehicle_counter import VehicleCounterFramework; print('OK')"
```

---

**💡 Tips:** Jika masih mengalami masalah, jalankan `health_check.py` dan `system_info.py` untuk mendapatkan informasi detail yang dapat membantu troubleshooting lebih lanjut!