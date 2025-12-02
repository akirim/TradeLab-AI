"""FastAPI main application."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
from typing import List

from .models import TrainRequest, TrainResponse, MetricsResponse, GraphDataPoint
from .services.data_service import DataService
from .services.feature_service import FeatureService
from .services.model_service import ModelService
from .utils.exceptions import (
    TradeLabException,
    DataFetchError,
    DataProcessingError,
    ModelTrainingError
)

# FastAPI uygulaması oluştur
app = FastAPI(
    title="TradeLab-AI API",
    description="Borsa verileri üzerinde makine öğrenmesi modeli eğitimi API'si",
    version="1.0.0"
)

# CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(TradeLabException)
async def trade_lab_exception_handler(request, exc: TradeLabException):
    """Custom exception handler."""
    status_code = 400
    if isinstance(exc, DataFetchError):
        status_code = 404
    elif isinstance(exc, ModelTrainingError):
        status_code = 500
    
    return JSONResponse(
        status_code=status_code,
        content={"detail": str(exc)}
    )


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "TradeLab-AI API",
        "version": "1.0.0",
        "endpoints": {
            "train": "/train (POST)"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/train", response_model=TrainResponse)
async def train_model(request: TrainRequest) -> TrainResponse:
    """
    Model eğitimi endpoint'i.
    
    Borsa verilerini çeker, feature'ları oluşturur,
    XGBoost modelini eğitir ve sonuçları döndürür.
    """
    try:
        # 1. Veri çekme
        data_service = DataService()
        df = data_service.fetch_stock_data(
            symbol=request.symbol,
            period=request.period
        )
        
        # 2. Feature engineering
        feature_service = FeatureService()
        df_with_features = feature_service.create_features(df)
        X, y = feature_service.create_target(df_with_features)
        
        # 3. Model eğitimi
        model_service = ModelService()
        model, metrics, confusion_matrix, probability, selected_features, base_model, optimal_threshold = model_service.train_model(
            X=X,
            y=y,
            n_estimators=request.n_estimators,
            max_depth=request.max_depth,
            learning_rate=request.learning_rate,
            test_size=request.test_size
        )
        
        # 4. Feature importance (model'den direkt XGBoost'a erişim)
        # base_model zaten XGBoost model'ini içermeli, ama wrapper varsa çıkar
        feature_importance = model_service.get_feature_importance(
            model=base_model,
            feature_names=selected_features
        )
        
        # 5. Karar (Adaptive Thresholds + Optimal Threshold ile)
        # Confidence score: ROC-AUC skorunu kullan (model güvenini gösterir)
        confidence_score = metrics.get('roc_auc', 0.5)
        decision = model_service.make_decision(probability, confidence_score, optimal_threshold)
        
        # 6. Grafik verileri (tarih ve kapanış fiyatı) - Optimize edilmiş
        # Orijinal df'den tarih ve close bilgisini al
        # DataService zaten reset_index yapıyor ve 'date' sütunu oluşturuyor
        graph_data = []
        
        # iterrows() yerine daha hızlı vectorized işlem
        if 'date' in df.columns:
            dates = df['date']
            closes = df['close']
            
            for date_val, close_val in zip(dates, closes):
                if pd.isna(date_val) or pd.isna(close_val):
                    continue
                
                try:
                    if isinstance(date_val, pd.Timestamp):
                        date_str = date_val.strftime('%Y-%m-%d')
                    else:
                        date_str = pd.to_datetime(date_val).strftime('%Y-%m-%d')
                    
                    graph_data.append(GraphDataPoint(
                        date=date_str,
                        close=float(close_val)
                    ))
                except Exception:
                    continue
        else:
            # Fallback: iterrows kullan (nadir durum)
            for _, row in df.iterrows():
                date_value = row.name if hasattr(row, 'name') else None
                if pd.isna(date_value):
                    continue
                
                try:
                    if isinstance(date_value, pd.Timestamp):
                        date_str = date_value.strftime('%Y-%m-%d')
                    else:
                        date_str = pd.to_datetime(date_value).strftime('%Y-%m-%d')
                    
                    graph_data.append(GraphDataPoint(
                        date=date_str,
                        close=float(row['close'])
                    ))
                except Exception:
                    continue
        
        # Response oluştur
        response = TrainResponse(
            metrics=MetricsResponse(**metrics),
            confusion_matrix=confusion_matrix,
            feature_importance=feature_importance,
            probability=probability,
            decision=decision,
            graph_data=graph_data
        )
        
        return response
        
    except TradeLabException as e:
        # Custom exception'lar zaten handler'da yakalanıyor
        raise
    except Exception as e:
        # Beklenmeyen hatalar
        raise HTTPException(
            status_code=500,
            detail=f"Beklenmeyen hata: {str(e)}"
        )

