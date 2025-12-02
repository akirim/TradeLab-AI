# TradeLab AI 🚀

Borsa verileri üzerinde makine öğrenmesi modeli eğitimi ve görselleştirme platformu.

## 📋 Proje Hakkında

TradeLab AI, XGBoost, LightGBM ve CatBoost ensemble modelleri kullanarak borsa tahminleri yapan modern bir web uygulamasıdır. FastAPI backend ve React frontend ile geliştirilmiştir.

## ✨ Özellikler

### Backend
- ✅ Yahoo Finance'dan veri çekme
- ✅ Gelişmiş feature engineering (RSI, MACD, SMA, EMA, Bollinger Bands)
- ✅ Ensemble Models (XGBoost + LightGBM + CatBoost)
- ✅ Hyperparameter optimizasyonu
- ✅ Model kalibrasyonu
- ✅ REST API (FastAPI)

### Frontend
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

## 🏗️ Proje Yapısı

```
TradeLab-AI/
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   └── services/
│   ├── requirements.txt
│   └── README.md
├── frontend/         # React + TypeScript frontend
│   ├── src/
│   ├── package.json
│   └── README.md
└── README.md
```

## 🚀 Hızlı Başlangıç

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Veya batch script kullanarak:
```bash
cd backend
start_server.bat
```

Backend varsayılan olarak `http://localhost:8000` adresinde çalışır.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend varsayılan olarak `http://localhost:3000` adresinde çalışır.

## 📖 Kullanım

1. **Backend'i başlatın**
   - Backend klasörüne gidin
   - Dependencies yükleyin: `pip install -r requirements.txt`
   - Sunucuyu başlatın: `uvicorn app.main:app --reload`

2. **Frontend'i başlatın**
   - Frontend klasörüne gidin
   - Dependencies yükleyin: `npm install`
   - Development server'ı başlatın: `npm run dev`

3. **Tarayıcıda açın**
   - Frontend: http://localhost:3000
   - Backend API Docs: http://localhost:8000/docs

4. **Model eğitimi yapın**
   - Hisse senedi sembolü girin (örn: AAPL, THYAO.IS)
   - Parametreleri ayarlayın
   - "Model Eğitimi Başlat" butonuna tıklayın
   - Sonuçları görüntüleyin

## 🔗 API Endpoints

- `POST /train` - Model eğitimi
- `GET /health` - Health check
- `GET /` - API bilgisi

Detaylı API dokümantasyonu: http://localhost:8000/docs

## 🛠️ Teknoloji Stack

### Backend
- Python 3.8+
- FastAPI
- XGBoost
- LightGBM (opsiyonel)
- CatBoost (opsiyonel)
- scikit-learn
- pandas
- yfinance

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- React Query
- Zustand
- React Hook Form
- Chart.js

## 📝 Örnek Kullanım

### Backend API Request

```json
{
  "symbol": "AAPL",
  "period": "2y",
  "n_estimators": 100,
  "max_depth": 3,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

### Response

```json
{
  "metrics": {
    "accuracy": 0.65,
    "precision": 0.68,
    "recall": 0.72,
    "f1": 0.70,
    "roc_auc": 0.73
  },
  "decision": "BUY",
  "probability": 0.72,
  "confusion_matrix": [[...], [...]],
  "feature_importance": {...},
  "graph_data": [...]
}
```

## 📚 Dokümantasyon

- [Backend README](backend/README.md)
- [Frontend README](frontend/README.md)
- [Backend API Docs](http://localhost:8000/docs)
- [Swagger Test Örnekleri](backend/SWAGGER_TEST_EXAMPLES.md)

## 🔧 Geliştirme

### Backend Geliştirme

```bash
cd backend
# Virtual environment oluştur (önerilir)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Geliştirme

```bash
cd frontend
npm install
npm run dev
```

## 📄 Lisans

MIT

## 👥 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request açın

## 🐛 Sorun Bildirimi

Sorun bildirmek için GitHub Issues kullanın.

---

**Not**: Bu proje eğitim amaçlıdır. Gerçek trading için kullanmadan önce kapsamlı testler yapın.

