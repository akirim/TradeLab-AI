# TradeLab-AI Frontend Geliştirme Planı 📋

## 🎯 Genel Bakış

Backend FastAPI ile hazır. Frontend, modern bir React + TypeScript uygulaması olarak geliştirilecek. Kullanıcı dostu, responsive ve dark/light theme destekli bir arayüz oluşturulacak.

---

## 🏗️ Teknoloji Stack

### Ana Framework & Dil
- **React 18+** (Function Components + Hooks)
- **TypeScript** (Type safety için)
- **Vite** (Hızlı build tool)

### UI Framework & Styling
- **Tailwind CSS** (Utility-first CSS framework)
- **Headless UI** (Accessible UI components)
- **Heroicons** (Icon library)

### State Management & Data Fetching
- **React Query (TanStack Query)** (Server state yönetimi)
- **Zustand** (Client state yönetimi - minimal, hafif)

### Grafik & Visualizasyon
- **Chart.js** veya **Recharts** (Grafik çizimi için)
- **React-Chartjs-2** (Chart.js wrapper)

### Form Yönetimi & Validasyon
- **React Hook Form** (Performanslı form yönetimi)
- **Zod** (Schema validation - TypeScript ile mükemmel uyum)

### HTTP Client
- **Axios** (API istekleri için)

### Diğer
- **date-fns** (Tarih formatlama)
- **clsx** (Conditional classnames)

---

## 📁 Proje Yapısı

```
frontend/
├── public/
│   └── favicon.ico
├── src/
│   ├── api/
│   │   ├── client.ts          # Axios instance
│   │   ├── endpoints.ts       # API endpoint tanımları
│   │   └── models.ts          # TypeScript type definitions
│   ├── components/
│   │   ├── common/            # Ortak componentler
│   │   │   ├── Button/
│   │   │   ├── Card/
│   │   │   ├── Input/
│   │   │   ├── Select/
│   │   │   ├── LoadingSpinner/
│   │   │   └── ErrorMessage/
│   │   ├── training/          # Training sayfası componentleri
│   │   │   ├── TrainingForm/
│   │   │   ├── MetricsCard/
│   │   │   ├── ConfusionMatrix/
│   │   │   ├── FeatureImportance/
│   │   │   ├── DecisionCard/
│   │   │   └── StockChart/
│   │   └── layout/            # Layout componentleri
│   │       ├── Header/
│   │       ├── Footer/
│   │       └── ThemeToggle/
│   ├── hooks/
│   │   ├── useTheme.ts
│   │   ├── useApi.ts
│   │   └── useLocalStorage.ts
│   ├── stores/
│   │   └── themeStore.ts
│   ├── utils/
│   │   ├── constants.ts
│   │   ├── formatters.ts
│   │   └── validators.ts
│   ├── styles/
│   │   └── index.css          # Tailwind directives
│   ├── App.tsx
│   ├── main.tsx
│   └── vite-env.d.ts
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.js
└── README.md
```

---

## 🎨 UI/UX Tasarım Prensipleri

### Tema Sistemi
- **Dark Mode** (Varsayılan)
- **Light Mode**
- Sistem temasına otomatik uyum
- LocalStorage'da tema tercihi saklama

### Renk Paleti
**Dark Theme:**
- Background: `#0F172A` (slate-900)
- Surface: `#1E293B` (slate-800)
- Primary: `#3B82F6` (blue-500)
- Success: `#10B981` (green-500)
- Danger: `#EF4444` (red-500)
- Warning: `#F59E0B` (amber-500)

**Light Theme:**
- Background: `#FFFFFF` (white)
- Surface: `#F8FAFC` (slate-50)
- Primary: `#2563EB` (blue-600)
- Success: `#059669` (green-600)
- Danger: `#DC2626` (red-600)
- Warning: `#D97706` (amber-600)

### Responsive Tasarım
- **Mobile First** yaklaşım
- Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)

---

## 📄 Sayfalar ve Özellikler

### 1. Ana Sayfa (`/`)
- **Hero Section**
  - Proje başlığı ve açıklama
  - Hızlı başlangıç butonu
  
- **Özellikler Kartları**
  - Model eğitimi
  - Görselleştirme
  - Karar desteği
  - Performans metrikleri

### 2. Model Eğitimi Sayfası (`/train`)
Ana sayfa olacak - kullanıcı buradan model eğitimi yapacak.

#### Form Bölümü (Sol Taraf)
- **Sembol Girişi**
  - Input field (örn: AAPL, THYAO.IS)
  - Autocomplete önerileri (popüler semboller)
  - Validasyon: Boş olamaz, uppercase otomatik dönüşüm

- **Veri Aralığı (Period)**
  - Radio buttons veya Select
  - Seçenekler: 1y, 2y, 5y, max

- **Model Parametreleri**
  - **N Estimators** (Ağaç sayısı)
    - Range slider: 10-500 (default: 100)
    - Number input ile manuel giriş
  
  - **Max Depth** (Maksimum derinlik)
    - Range slider: 1-10 (default: 3)
    - Number input ile manuel giriş
  
  - **Learning Rate** (Öğrenme hızı)
    - Range slider: 0.01-0.5 (default: 0.1)
    - Step: 0.01
    - Number input ile manuel giriş
  
  - **Test Size** (Test veri seti oranı)
    - Range slider: 0.1-0.4 (default: 0.2)
    - Step: 0.05

- **Submit Butonu**
  - Loading state gösterimi
  - Disable durumu

#### Sonuç Bölümü (Sağ Taraf / Alt Kısım)

**1. Karar Kartı (En Üstte)**
- Büyük, göze çarpan tasarım
- **BUY**: Yeşil renk, yukarı ok ikonu
- **SELL**: Kırmızı renk, aşağı ok ikonu
- **HOLD**: Sarı/turuncu renk, yatay çizgi ikonu
- Probability yüzdesi gösterimi
- Confidence score gösterimi

**2. Performans Metrikleri Kartı**
- Grid layout (2x3)
- **Accuracy** (%)
- **Precision** (%)
- **Recall** (%)
- **F1 Score** (%)
- **ROC-AUC** (%)
- Her metrik için:
  - Büyük sayı gösterimi
  - Renk kodlaması (yeşil: iyi, kırmızı: kötü)
  - Trend indicator (opsiyonel)

**3. Karışıklık Matrisi (Confusion Matrix)**
- 2x2 tablo gösterimi
- Heatmap renk kodlaması
- Hücrelerde sayı ve yüzde gösterimi
- Etiketler: True/False Positive/Negative

**4. Özellik Önemi (Feature Importance)**
- Horizontal bar chart
- En önemli 10 özellik gösterimi
- Sıralama (en yüksekten en düşüğe)
- Her özellik için değer gösterimi

**5. Fiyat Grafiği (Stock Chart)**
- Line chart (Chart.js/Recharts)
- X ekseni: Tarih (date)
- Y ekseni: Kapanış fiyatı (close)
- Zoom/Pan özelliği (opsiyonel)
- Tooltip ile detaylı bilgi

---

## 🔧 Component Detayları

### 1. TrainingForm Component
- Form validasyonu (Zod schema)
- React Hook Form entegrasyonu
- Hata mesajları gösterimi
- Loading state yönetimi
- Submit handler

### 2. MetricsCard Component
- Grid layout
- Reusable metric display
- Animasyon (fade-in)

### 3. ConfusionMatrix Component
- 2x2 table rendering
- Heatmap visualization
- Responsive design

### 4. FeatureImportance Component
- Horizontal bar chart
- Sıralama fonksiyonu
- Limit (top 10)

### 5. StockChart Component
- Line chart rendering
- Date formatting
- Responsive sizing

### 6. DecisionCard Component
- Conditional styling (BUY/SELL/HOLD)
- Icon display
- Probability gösterimi
- Animasyon (pulse effect)

---

## 🔌 API Entegrasyonu

### API Client Yapısı
```typescript
// api/client.ts
- Base URL: http://localhost:8000
- Timeout: 30000ms (30 saniye)
- Error handling
- Request/Response interceptors
```

### Endpoints
- `POST /train` - Model eğitimi
- `GET /health` - Health check
- `GET /` - API bilgisi

### React Query Entegrasyonu
- `useTrainModel` hook
- Optimistic updates
- Error handling
- Loading states
- Cache yönetimi

---

## ✅ Özellikler

### Temel Özellikler
- ✅ Model eğitimi formu
- ✅ Sonuç görselleştirmesi
- ✅ Responsive tasarım
- ✅ Dark/Light theme
- ✅ Loading states
- ✅ Error handling
- ✅ Form validasyonu

### İleri Seviye Özellikler (Opsiyonel)
- ⏳ Geçmiş eğitim kayıtları (LocalStorage)
- ⏳ Favori semboller listesi
- ⏳ Grafik export (PNG/PDF)
- ⏳ Sonuçları paylaşma (URL parametreleri)
- ⏳ Keyboard shortcuts
- ⏳ Progress bar (eğitim sırasında)

---

## 🎯 Geliştirme Aşamaları

### Faz 1: Proje Kurulumu
1. Vite + React + TypeScript projesi oluştur
2. Dependencies yükle
3. Tailwind CSS yapılandır
4. Temel klasör yapısını oluştur
5. Routing yapılandır (React Router)

### Faz 2: Temel Componentler
1. Layout componentleri (Header, Footer)
2. Theme toggle component
3. Common components (Button, Card, Input, etc.)
4. Loading ve Error componentleri

### Faz 3: API Entegrasyonu
1. Axios client kurulumu
2. TypeScript type definitions
3. React Query setup
4. API hook'ları

### Faz 4: Training Sayfası
1. TrainingForm component
2. Form validasyonu
3. API entegrasyonu
4. Loading/Error states

### Faz 5: Sonuç Görselleştirmeleri
1. DecisionCard component
2. MetricsCard component
3. ConfusionMatrix component
4. FeatureImportance component
5. StockChart component

### Faz 6: Styling & Polish
1. Dark/Light theme tam entegrasyon
2. Animasyonlar
3. Responsive optimizasyonlar
4. UX iyileştirmeleri

### Faz 7: Test & Dokümantasyon
1. Component testleri (opsiyonel)
2. README.md güncelleme
3. Deployment hazırlığı

---

## 📦 Package.json Dependencies

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "@tanstack/react-query": "^5.12.0",
    "zustand": "^4.4.7",
    "axios": "^1.6.2",
    "react-hook-form": "^7.48.2",
    "zod": "^3.22.4",
    "@hookform/resolvers": "^3.3.2",
    "chart.js": "^4.4.0",
    "react-chartjs-2": "^5.2.0",
    "date-fns": "^2.30.0",
    "clsx": "^2.0.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "typescript": "^5.3.3",
    "vite": "^5.0.8",
    "tailwindcss": "^3.3.6",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32",
    "@headlessui/react": "^1.7.17",
    "@heroicons/react": "^2.1.1"
  }
}
```

---

## 🚀 Başlangıç Komutları

```bash
# Proje oluşturma
npm create vite@latest frontend -- --template react-ts

# Dependencies yükleme
cd frontend
npm install

# Development server
npm run dev

# Build
npm run build

# Preview production build
npm run preview
```

---

## 📝 Notlar

1. **Backend Entegrasyonu**: Backend `http://localhost:8000` adresinde çalışmalı
2. **CORS**: Backend'de CORS zaten açık (`allow_origins=["*"]`)
3. **Error Handling**: Tüm API hataları kullanıcı dostu mesajlarla gösterilecek
4. **Performance**: Büyük grafikler için lazy loading düşünülebilir
5. **Accessibility**: ARIA labels ve keyboard navigation desteği

---

## ✅ Onaylanması Gerekenler

- [ ] Teknoloji stack onayı
- [ ] UI/UX tasarım yaklaşımı
- [ ] Component yapısı
- [ ] Geliştirme aşamaları
- [ ] Ek özellik istekleri varsa belirtilmeli

---

**Plan onaylandıktan sonra geliştirmeye başlanacaktır! 🚀**

