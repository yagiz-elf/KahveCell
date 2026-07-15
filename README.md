# ☕ KahveCell — Dijital Kahve Abonelik Platformu

[![React](https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square&logo=react)](https://react.dev)
[![Node.js](https://img.shields.io/badge/Backend-Node.js-339933?style=flat-square&logo=node.js)](https://nodejs.org)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=flat-square&logo=postgresql)](https://www.postgresql.org)
[![License](https://img.shields.io/badge/License-MIT-green.style=flat-square)](#)

KahveCell, bir telekom operatörünün dijital servis ekosistemini günlük yaşam alışkanlıklarına entegre ederek müşteri sadakatini artırmayı hedefleyen, uçtan uca tasarlanmış **konum tabanlı bir dijital kahve abonelik platformudur**.

Kullanıcılar mobil ödeme simülasyonu ile aylık kahve paketleri satın alabilir, harita üzerinden yakındaki anlaşmalı kahve dükkânlarını keşfedebilir, siparişlerini özelleştirerek oluşturabilir ve dükkânda teslim alırken güvenlik doğrulamalı QR kod sistemini kullanabilirler.

---

## 🚀 Proje Özellikleri (Fonksiyonel Gereksinimler)

### 👥 Kullanıcı Yönetimi
- **GSM & OTP Girişi:** GSM numarası ve SMS OTP doğrulaması (Simüle OTP kodu: `1234`) ile hızlı kayıt ve giriş akışı[cite: 1].
- **Güvenlik:** JWT ve Refresh Token mekanizmaları ile korunan kimlik doğrulama[cite: 1].
- **Rol Tabanlı Erişim Kontrolü (RBAC):** `CUSTOMER`, `SHOP_OWNER` ve `ADMIN` rolleri için ayrıştırılmış API yetkileri ve arayüz görünümleri[cite: 1].

### 💳 Abonelik & Mobil Ödeme Sistemi
- **Paket Seçenekleri:** *Starter* (10 kahve/ay), *Premium* (20 kahve/ay + 2 misafir) ve *Unlimited* (Sınırsız kahve + 5 misafir) paket yapıları[cite: 1].
- **Ödeme Simülasyonu:** `POST /api/v1/payments/process` API'si üzerinden 3D Secure ve kart doğrulama simülasyonu[cite: 1]. 
  - *Başarılı Ödeme Kartı:* `4242-4242-4242-4242`[cite: 1]
  - *Başarısız Ödeme Kartı:* `4000-0000-0000-0002`[cite: 1]
- **Kredi Takibi:** Sipariş tamamlandığında kullanıcının aylık kalan kahve hakkından (kredisinden) otomatik düşüm mekanizması[cite: 1].

### 📍 Dükkân Keşfi & Harita Entegrasyonu
- **Konum Tabanlı Arama:** Haversine formülü / Spatial indexing kullanılarak kullanıcının mevcut koordinatlarına en yakın dükkânları mesafe, puan ve çalışma durumuna göre filtreleme[cite: 1].
- **İnteraktif Harita:** Leaflet/Mapbox/Google Maps entegrasyonu ile yakındaki dükkânların görselleştirilmesi[cite: 1].
- **Dükkân Detayı:** Çalışma saatleri, puanlar, mesafeler ve dükkâna özel dinamik menüler[cite: 1].

### 🛒 Sipariş ve QR Güvenliği
- **Özelleştirilebilir Sipariş:** Boyut (S/M/L), süt/şeker tercihleri, ek shot ve alerjen filtreleri ile kahve kişiselleştirme[cite: 1].
- **Güvenli QR Kod Oluşturma:** Dükkânda sahteciliği önlemek amacıyla HMAC-SHA256 imzalı şifreli QR kod üretimi[cite: 1].
- **Dükkân Sahibi Paneli:** Gelen siparişlerin durumunu anlık olarak (`Kabul Edildi` ➔ `Hazırlanıyor` ➔ `Hazır` ➔ `Teslim Edildi`) güncelleyen dinamik akış yönetimi[cite: 1].

---

## 🛠️ Teknoloji Yığını (Tech Stack)

### Frontend (Önyüz)
- **Framework:** React.js / Vite
- **Harita Kütüphanesi:** Leaflet.js / Mapbox-GL
- **State Management:** Zustand / Redux Toolkit
- **Tasarım & UI:** Tailwind CSS (Modern, Responsive ve Mobil Öncelikli Tasarım)
- **Form Yönetimi:** Formik / React Hook Form + Yup (İstemci tarafı validasyonları)

### Backend (Arka Plan)
- **Çalışma Ortamı & Framework:** Node.js / Express.js (RESTful API Tasarımı)
- **Veritabanı:** PostgreSQL (İlişkisel Veritabanı) + Sequelize ORM / Prisma
- **Kimlik Doğrulama:** JWT (JSON Web Token) + bcryptjs
- **Güvenlik:** Helmet, CORS, Express Rate Limit

---

## 📁 Proje Klasör Yapısı

```text
KahveCell/
├── frontend/             # Kullanıcı Arayüzü (React)
│   ├── src/
│   │   ├── components/   # Ortak UI Bileşenleri (Harita, QR, Kartlar vb.)
│   │   ├── pages/        # Sayfalar (Giriş, Keşfet, Profil, Dükkân Paneli)
│   │   ├── store/        # Global State Yönetimi (Zustand/Redux)
│   │   └── utils/        # Yardımcı Fonksiyonlar (API çağrıları, Mesafe Hesaplama)
│   └── package.json
│
└── backend/              # Sunucu & API Servisleri (Node.js)
    ├── src/
    │   ├── controllers/  # İstekleri Karşılayan ve Yanıtlayan Katman
    │   ├── services/     # İş Mantığının Yürütüldüğü Katman (Business Logic)
    │   ├── models/       # PostgreSQL Tablo Şemaları (User, Shop, Order, vb.)
    │   ├── middlewares/  # Yetkilendirme (Auth) ve Validasyon Ara Yazılımları
    │   └── utils/        # QR İmzalama (HMAC-SHA256), Haversine Formülü
    ├── db/
    │   ├── migrations/   # Versiyonlanmış Veritabanı Şemaları
    │   └── seeders/      # Ön Tanımlı Dükkân, Paket ve Ürün Verileri
    └── package.json

