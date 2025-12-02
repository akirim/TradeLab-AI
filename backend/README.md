# TradeLab-AI Backend 🚀

Stock market prediction backend using XGBoost, LightGBM, and CatBoost ensemble models.

## Features

- ✅ Stock data fetching (Yahoo Finance via yahooquery/yfinance)
- ✅ Advanced feature engineering (RSI, MACD, SMA, EMA, Bollinger Bands, Lag features, Rolling statistics)
- ✅ Ensemble Models (XGBoost + LightGBM + CatBoost)
- ✅ Optimized hyperparameters and threshold tuning
- ✅ Model calibration and class imbalance handling
- ✅ REST API with FastAPI

## Installation

```bash
cd backend
pip install -r requirements.txt
```

## Requirements

- Python 3.8+
- FastAPI
- XGBoost (required)
- LightGBM (optional, for ensemble)
- CatBoost (optional, for ensemble)

## Quick Start

### Start Server

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the batch script:

```bash
start_server.bat
```

### Check Installed Libraries

```bash
python check_ensemble_libraries.py
```

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### POST /train

Train a model on stock data.

**Request Body:**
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

**Response:**
- Metrics (accuracy, precision, recall, F1, ROC-AUC)
- Confusion matrix
- Feature importance
- Trading decision (BUY/SELL/HOLD)
- Probability
- Graph data

## Documentation

- **ENSEMBLE_MODELS_GUIDE.md** - Ensemble models kullanım kılavuzu
- **CHECK_LIBRARIES.md** - Kütüphane kontrol kılavuzu
- **OPTIMIZATION_SUMMARY.md** - Optimizasyon özeti
- **SWAGGER_TEST_EXAMPLES.md** - Test örnekleri

## Model Performance

The backend uses ensemble models for better accuracy:
- **XGBoost** (always used)
- **LightGBM** (if available, 100+ data points)
- **CatBoost** (if available, 200+ data points)

Expected improvements with ensemble:
- **+8-15% accuracy** increase
- More balanced predictions
- Better generalization

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   ├── services/
│   │   ├── data_service.py      # Data fetching
│   │   ├── feature_service.py   # Feature engineering
│   │   └── model_service.py     # Model training
│   └── utils/
│       └── exceptions.py    # Custom exceptions
├── requirements.txt
├── README.md
└── start_server.bat
```

## License

MIT
