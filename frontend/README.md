# TradeLab AI Frontend

Modern React + TypeScript frontend uygulaması. Borsa verileri üzerinde makine öğrenmesi modeli eğitimi ve görselleştirme için kullanıcı dostu bir arayüz sunar.

## 🚀 Özellikler

- ✅ Modern ve responsive tasarım
- ✅ Dark/Light tema desteği
- ✅ Model eğitimi formu
- ✅ Sonuç görselleştirmeleri:
  - Karar kartı (BUY/SELL/HOLD)
  - Performans metrikleri
  - Karışıklık matrisi
  - Özellik önemi grafiği
  - Fiyat grafiği
- ✅ Form validasyonu
- ✅ Loading ve error states
- ✅ API entegrasyonu

## 📋 Gereksinimler

- Node.js 18+ 
- npm veya yarn

## 🔧 Kurulum

```bash
# Dependencies yükle
npm install

# Development server başlat
npm run dev

# Production build
npm run build

# Production build önizleme
npm run preview
```

## 🌐 Geliştirme

Uygulama varsayılan olarak `http://localhost:3000` adresinde çalışır.

### Backend Bağlantısı

Backend API varsayılan olarak `http://localhost:8000` adresinde çalışmalıdır.

Farklı bir backend URL'i kullanmak için `.env` dosyası oluşturun:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 📁 Proje Yapısı

```
frontend/
├── src/
│   ├── api/              # API client ve endpoints
│   ├── components/       # React componentleri
│   │   ├── common/      # Ortak componentler
│   │   ├── training/    # Training sayfası componentleri
│   │   └── layout/      # Layout componentleri
│   ├── hooks/           # Custom hooks
│   ├── pages/           # Sayfa componentleri
│   ├── stores/          # State management
│   ├── styles/          # CSS dosyaları
│   └── utils/           # Utility fonksiyonları
├── public/              # Statik dosyalar
└── package.json
```

## 🎨 Teknoloji Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Query** - Server state management
- **Zustand** - Client state management
- **React Hook Form** - Form management
- **Zod** - Schema validation
- **Chart.js** - Grafik görselleştirme
- **Axios** - HTTP client

## 📝 Kullanım

1. Backend sunucusunu başlatın (port 8000)
2. Frontend geliştirme sunucusunu başlatın: `npm run dev`
3. Tarayıcıda `http://localhost:3000` adresini açın
4. Hisse senedi sembolü girin (örn: AAPL, THYAO.IS)
5. Parametreleri ayarlayın ve "Model Eğitimi Başlat" butonuna tıklayın
6. Sonuçları görüntüleyin

## 🔗 Bağlantılar

- Backend API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Frontend: http://localhost:3000

## 📄 Lisans

MIT

