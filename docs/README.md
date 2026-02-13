# 📚 Dokumentasi Hitung Kendaraan

Panduan lengkap untuk sistem vehicle counter berbasis YOLOv8.

## 🚀 Mulai Cepat

| Tujuan | Dokumen |
|--------|---------|
| **Baru pertama kali?** | [START_HERE.md](START_HERE.md) |
| **Setup & instalasi** | [QUICKSTART_v2.md](QUICKSTART_v2.md) |
| **Cara menggunakan** | [CONTOH_PENGGUNAAN_CURRENT.md](CONTOH_PENGGUNAAN_CURRENT.md) |
| **Bantuan & masalah** | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) |

---

## 📖 Dokumentasi Teknis

### Arsitektur Sistem
- [UML_CLASSES.md](UML_CLASSES.md) - Struktur class dan komponen
- [UML_SEQUENCES.md](UML_SEQUENCES.md) - Alur proses sistem
- [UML_USECASE.md](UML_USECASE.md) - Kasus penggunaan
- [UML_SUMMARY.md](UML_SUMMARY.md) - Ringkasan arsitektur

### Laporan & Audit
- [FINAL_AUDIT_SUMMARY.md](FINAL_AUDIT_SUMMARY.md) - Ringkasan audit akhir
- [DATABASE_VERIFICATION_REPORT.md](DATABASE_VERIFICATION_REPORT.md) - Verifikasi database
- [PROJECT_FINAL_COMPLETION.md](PROJECT_FINAL_COMPLETION.md) - Laporan penyelesaian proyek
- [CLASS_FILTERING_UPDATE.md](CLASS_FILTERING_UPDATE.md) - Update filtering kelas kendaraan

---

## 📋 Fitur Utama

✅ **Vehicle Detection** - Deteksi kendaraan real-time dengan YOLOv8n  
✅ **Real-time Tracking** - Pelacakan dengan ID persisten  
✅ **Direction Counting** - Penghitungan berdasarkan arah (UP/DOWN)  
✅ **Web Dashboard** - Interface web untuk monitoring  
✅ **User Authentication** - Sistem login aman  
✅ **Multi-Source** - Support video, CCTV, YouTube  
✅ **Data Export** - Export ke Excel/PDF/JSON  
✅ **Database Persistence** - Penyimpanan data terstruktur  

---

## 🔧 Konfigurasi

**Vehicle Classes:**
- 0 → motor (motorcycle)
- 1 → mobil (car)
- 2 → bus (bus)
- 3 → truk (truck)
- 4 → lain_lain (other)

**Detection Settings:**
- Model: YOLOv8n
- Confidence Threshold: 0.45
- Device: CPU/GPU (auto-detect)

---

## 📁 Struktur Folder

```
hitung-kendaraan/
├── vehicle_counter/       # Paket utama
│   ├── core/             # Detector, Tracker, Counter
│   ├── web/              # Flask aplikasi
│   ├── database/         # Models & repository
│   ├── auth/             # Autentikasi
│   └── config/           # Konfigurasi
├── templates/            # HTML templates
├── static/               # CSS & JavaScript
├── models/               # Model YOLO
├── logs/                 # File log
├── docs/                 # Dokumentasi (folder ini)
├── config/               # Config files
├── app.py                # Entry point
└── requirements.txt      # Dependencies
```

---

## 🌐 Akses Aplikasi

Setelah menjalankan `python app.py`:

| Fitur | URL |
|-------|-----|
| Login | http://localhost:5000/login |
| Counting | http://localhost:5000/count |
| Dashboard | http://localhost:5000/dashboard |
| API | http://localhost:5000/api/counts |

**Default Credentials:**
- Username: `admin`
- Password: `admin123`

---

## ✅ Status Sistem

🟢 **Fully Operational**
- ✅ Detection working with class filtering
- ✅ Database saving correctly
- ✅ Authentication active
- ✅ Dashboard displaying stats
- ✅ All API endpoints responsive

---

## 📞 Support

Jika ada masalah, lihat [TROUBLESHOOTING.md](TROUBLESHOOTING.md) untuk solusi umum.

---

**Last Updated:** 28 January 2026  
**Version:** 2.0.0  
**Status:** Production Ready ✅
