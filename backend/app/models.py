"""Pydantic models for request and response validation."""

from typing import List, Dict, Literal
from pydantic import BaseModel, Field, field_validator


class TrainRequest(BaseModel):
    """Request model for model training endpoint."""
    
    symbol: str = Field(..., description="Borsa sembolü (örn: THYAO.IS)")
    period: Literal["1y", "2y", "5y", "max"] = Field(
        default="2y",
        description="Veri aralığı"
    )
    n_estimators: int = Field(
        default=100,
        ge=10,
        le=500,
        description="Ağaç sayısı"
    )
    max_depth: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maksimum derinlik"
    )
    learning_rate: float = Field(
        default=0.1,
        ge=0.01,
        le=0.5,
        description="Öğrenme hızı"
    )
    test_size: float = Field(
        default=0.2,
        ge=0.1,
        le=0.4,
        description="Test veri seti oranı"
    )
    
    @field_validator('symbol')
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        """Sembol validasyonu."""
        if not v or not v.strip():
            raise ValueError("Sembol boş olamaz")
        return v.strip().upper()


class MetricsResponse(BaseModel):
    """Model metrikleri."""
    accuracy: float = Field(..., description="Doğruluk skoru")
    precision: float = Field(..., description="Kesinlik skoru")
    recall: float = Field(..., description="Duyarlılık skoru")
    f1: float = Field(..., description="F1 skoru")
    roc_auc: float = Field(default=0.0, description="ROC-AUC skoru")


class GraphDataPoint(BaseModel):
    """Grafik veri noktası."""
    date: str = Field(..., description="Tarih (YYYY-MM-DD formatında)")
    close: float = Field(..., description="Kapanış fiyatı")


class TrainResponse(BaseModel):
    """Response model for model training endpoint."""
    
    metrics: MetricsResponse = Field(..., description="Model performans metrikleri")
    confusion_matrix: List[List[int]] = Field(..., description="Karışıklık matrisi")
    feature_importance: Dict[str, float] = Field(..., description="Özellik önem skorları")
    probability: float = Field(..., ge=0.0, le=1.0, description="Yükseliş olasılığı")
    decision: Literal["BUY", "SELL", "HOLD"] = Field(..., description="Trading kararı")
    graph_data: List[GraphDataPoint] = Field(..., description="Grafik verileri")

