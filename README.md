# 🚗 Hitung Kendaraan

> Sistem penghitung kendaraan real-time menggunakan **YOLOv8m** dengan Flask web interface

[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://python.org)
[![YOLOv8](https://img.shields.io/badge/YOLOv8m-COCO-green.svg)](https://github.com/ultralytics/ultralytics)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-red.svg)](https://flask.palletsprojects.com/)

## 🎯 Model Detection

Menggunakan **YOLOv8m** pretrained COCO dengan mapping ke bahasa Indonesia:

| COCO Class | ID | Label Indonesia |
|------------|-----|-----------------|
| motorcycle | 3   | 🏍️ Motor        |
| car        | 2   | 🚗 Mobil        |
| bus        | 5   | 🚌 Bus          |
| truck      | 7   | 🚛 Truk         |

- Default confidence threshold: **0.35** (dapat diatur via Dashboard)
- Model path: `models/yolov8m.pt`

## ✨ Features

- **Multi-Source Input**: Video file, YouTube, CCTV stream (RTSP)
- **Real-time Detection**: YOLOv8m dengan COCO class mapping
- **Direction Counting**: Deteksi arah NAIK/TURUN
- **Web Dashboard**: Settings, statistics, export data
- **Database**: MySQL dengan penyimpanan per-menit
- **Export**: Excel & PDF report

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Database MySQL

```bash
python setup_database.py
```

### 3. Konfigurasi `.env`

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=hitung_kendaraan

MODEL_PATH=models/yolov8m.pt
CONFIDENCE_THRESHOLD=0.35
```

### 4. Jalankan Aplikasi

```bash
python app.py
```

### 5. Buka Browser

```
http://localhost:5000/login

Username: admin
Password: admin123
```

## 📁 Project Structure

```
hitung-kendaraan/
├── app.py                    # Entry point
├── requirements.txt          # Dependencies
├── .env                      # Environment config
│
├── models/
│   └── yolov8m.pt           # YOLOv8m model (COCO)
│
├── vehicle_counter/          # Main package
│   ├── core/                 # Detection engine
│   │   ├── detector.py       # YOLOv8 + COCO mapping
│   │   ├── tracker.py        # Vehicle tracking
│   │   ├── counter.py        # Counting logic
│   │   └── stream.py         # Video stream
│   ├── database/             # MySQL layer
│   ├── web/                  # Flask routes
│   ├── reports/              # Export (Excel/PDF)
│   ├── auth/                 # Authentication
│   └── config/               # Settings
│
├── templates/                # HTML templates
│   ├── index.html            # Home page
│   ├── count.html            # Counting page
│   └── dashboard.html        # Dashboard + Settings
│
├── static/                   # CSS assets
├── uploads/                  # Uploaded videos
└── docs/                     # Documentation
```

## ⚙️ Configuration

### Via Dashboard UI

Buka **Dashboard > ⚙️ Pengaturan** untuk mengatur:
- **Confidence Threshold** (0.1 - 0.9)
- **Posisi Garis Hitung** (0.2 - 0.8)

### Via Environment (.env)

```env
# Database MySQL
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=password
DB_NAME=hitung_kendaraan

# Model
MODEL_PATH=models/yolov8m.pt
CONFIDENCE_THRESHOLD=0.35

# Flask
FLASK_SECRET_KEY=your-secret-key
```

## 🔐 Authentication

Login diperlukan untuk mengakses halaman counting dan dashboard.

**Default credentials:**
- Username: `admin`
- Password: `admin123`

## 📊 Database Schema

Database MySQL `hitung_kendaraan`:

```sql
-- Tabel utama untuk menyimpan hitungan
CREATE TABLE counting_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    timestamp DATETIME,
    motor_naik INT, motor_turun INT,
    mobil_naik INT, mobil_turun INT,
    bus_naik INT, bus_turun INT,
    truk_naik INT, truk_turun INT,
    source_name VARCHAR(255)
);
```

## 📝 License

MIT License
