# 🎫 BiletCell — Etkinlik Biletleme Platformu

> **Turkcell CodeNight 2026** — Tam kapsamlı etkinlik biletleme platformu

![BiletCell](https://img.shields.io/badge/BiletCell-Turkcell%20CodeNight%202026-00A0D2?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-009688?style=flat-square&logo=fastapi)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql)
![Vanilla JS](https://img.shields.io/badge/Frontend-Vanilla%20JS-F7DF1E?style=flat-square&logo=javascript)

---

## 🚀 Hızlı Başlangıç

### 1. Backend (FastAPI)

```bash
cd backend

# .env dosyasını oluştur ve MySQL şifresini gir
copy .env.example .env
# .env içinde DATABASE_URL satırını düzenle

# Bağımlılıkları yükle
pip install -r requirements.txt

# Seed verilerini oluştur (DB tabloları + test verileri)
python seed.py

# Sunucuyu başlat
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API Swagger Docs: **http://localhost:8000/docs**

### 2. Frontend

Frontend'i açmak için bir local server kullanın:

```bash
# VS Code Live Server eklentisi ile frontend/ klasörünü açın
# veya:
cd frontend
python -m http.server 5500
```

Tarayıcıda aç: **http://localhost:5500/index.html**

---

## 🧪 Test Giriş Bilgileri

| Rol | Telefon | OTP |
|-----|---------|-----|
| 🔴 Admin | `05321000001` | `1234` |
| 🟡 Organizatör | `05321000002` | `1234` |
| 🟢 Müşteri | `05321000004` | `1234` |

### 💳 Paycell Test Kartları

| Kart | Sonuç |
|------|-------|
| `4242 4242 4242 4242` | ✅ Başarılı |
| `4000 0000 0000 0002` | ❌ Başarısız |

---

## 🏗️ Proje Yapısı

```
biletCell/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── api/v1/            # REST API route'ları
│   │   │   ├── auth.py        # Kimlik doğrulama
│   │   │   ├── events.py      # Etkinlik CRUD
│   │   │   ├── tickets.py     # Biletleme & Ödeme
│   │   │   ├── admin.py       # Admin paneli
│   │   │   ├── organizer.py   # Organizatör paneli
│   │   │   └── venues.py      # Mekan bilgileri
│   │   ├── core/              # Güvenlik, DB, Config
│   │   ├── models/            # SQLAlchemy ORM modelleri
│   │   ├── schemas/           # Pydantic validasyon
│   │   ├── services/          # İş mantığı katmanı
│   │   └── utils/             # QR kod üretici
│   ├── seed.py                # Test verisi oluşturucu
│   ├── main.py                # FastAPI uygulama girişi
│   └── requirements.txt
├── frontend/                   # Vanilla JS Frontend
│   ├── index.html             # Giriş + Landing
│   ├── events.html            # Etkinlik keşfi
│   ├── event-detail.html      # Koltuk haritası
│   ├── checkout.html          # Paycell ödeme
│   ├── my-tickets.html        # Biletlerim & QR
│   ├── admin/dashboard.html   # Admin paneli
│   ├── organizer/dashboard.html # Organizatör paneli
│   ├── css/style.css          # Turkcell tasarım sistemi
│   └── js/
│       ├── api.js             # API istemcisi
│       └── auth.js            # Auth & yardımcılar
└── database/
    ├── schema.sql             # MySQL DDL
    └── seed.sql               # MySQL DML
```

---

## ✨ Özellikler

### 🔐 Kimlik Doğrulama
- GSM numarası + OTP (simülasyon: 1234)
- JWT Access Token + Refresh Token
- 3 farklı rol: Müşteri, Organizatör, Admin

### 🎭 Etkinlik Yönetimi
- Kategori, şehir, tarih, fiyat filtreleme
- 7 etkinlik türü (Konser, Tiyatro, Spor, Festival, Stand-up, Konferans)
- Organizatör etkinlik CRUD

### 💺 Koltuk Sistemi
- İnteraktif SVG koltuk haritası
- State machine: Boş → Seçili → Satılmış
- 5 dakikalık geçici kilit (concurrency control)
- Maksimum 4 bilet/sipariş

### 💳 Ödeme (Paycell Simülasyonu)
- Sanal kart gösterimi
- 4242... → Başarılı, 4000... → Başarısız
- Turkcell aboneye otomatik %10 indirim

### 🎟️ Biletleme
- QR kodlu dijital bilet (Turkcell mavisi)
- 24 saat öncesine kadar iptal
- Organizatör QR doğrulama paneli

### 📊 Organizatör Analitiği
- Doluluk oranı
- Toplam gelir ve satış istatistikleri
- Bilet kullanım takibi

---

## 🛠️ Teknoloji Stack

| Katman | Teknoloji |
|--------|-----------|
| Backend | Python FastAPI |
| Veritabanı | MySQL (SQLAlchemy ORM) |
| Auth | JWT + Refresh Token (python-jose) |
| QR Kod | qrcode + Pillow |
| Frontend | Vanilla HTML/CSS/JavaScript |
| Tasarım | Glassmorphism, Turkcell brand |

---

## 📡 API Endpoints

Tüm detaylar için: **http://localhost:8000/docs**

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | /api/v1/auth/register | Kayıt + OTP |
| POST | /api/v1/auth/verify-otp | OTP doğrula |
| POST | /api/v1/auth/login | Direct login |
| GET | /api/v1/events | Etkinlikler |
| GET | /api/v1/events/:id/seats | Koltuk haritası |
| POST | /api/v1/seats/lock | Koltuk kilitle |
| POST | /api/v1/orders | Sipariş oluştur |
| POST | /api/v1/payments/process | Ödeme yap |
| GET | /api/v1/orders/me | Biletlerim |
| POST | /api/v1/tickets/verify | QR doğrulama |

---

## 🎯 Değerlendirme Kriterleri Karşılaması

- ✅ MySQL 3NF normalize şema (7 ana tablo)
- ✅ JWT + Refresh Token güvenlik
- ✅ Rol bazlı yetkilendirme (Müşteri/Organizatör/Admin)
- ✅ GSM + OTP giriş simülasyonu
- ✅ Kategori/tarih/şehir filtreleme
- ✅ SVG koltuk haritası
- ✅ 5 dakikalık kilit mekanizması
- ✅ Paycell ödeme simülasyonu
- ✅ QR kodlu dijital bilet
- ✅ %10 Turkcell abone indirimi
- ✅ Loading/Error/Empty state yönetimi
- ✅ Organizatör analitik paneli
- ✅ QR doğrulama (organizatör)
- ✅ Turkcell marka kimliğine uygun UI
- ✅ Swagger/OpenAPI dokümantasyonu

Başarılar! 🎫 Kodla biletini kes.
