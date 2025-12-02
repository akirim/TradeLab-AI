"""Feature engineering service using pandas and numpy."""

import pandas as pd
import numpy as np
from typing import Tuple
from ..utils.exceptions import DataProcessingError


class FeatureService:
    """Service for feature engineering."""
    
    @staticmethod
    def _calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
        """RSI (Relative Strength Index) hesaplar."""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def _calculate_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """MACD (Moving Average Convergence Divergence) hesaplar."""
        ema_fast = prices.ewm(span=fast, adjust=False).mean()
        ema_slow = prices.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    @staticmethod
    def _calculate_bollinger_bands(prices: pd.Series, period: int = 20, std_dev: int = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Bollinger Bands hesaplar."""
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        return upper_band, sma, lower_band
    
    @staticmethod
    def create_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Teknik indikatörleri hesaplar ve feature'ları oluşturur.
        
        Args:
            df: OHLCV verilerini içeren DataFrame
            
        Returns:
            DataFrame: Feature'ları içeren DataFrame
            
        Raises:
            DataProcessingError: Feature oluşturma hatası durumunda
        """
        try:
            df = df.copy()
            
            # Başlangıç veri sayısını logla
            initial_count = len(df)
            print(f"🔧 Feature engineering başlangıç: {initial_count} satır")
            
            # RSI (Relative Strength Index)
            df['rsi'] = FeatureService._calculate_rsi(df['close'], period=14)
            
            # MACD (Moving Average Convergence Divergence)
            macd_line, signal_line, histogram = FeatureService._calculate_macd(df['close'])
            df['macd'] = macd_line
            df['macd_signal'] = signal_line
            df['macd_hist'] = histogram
            
            # SMA (Simple Moving Average) - Dinamik window'lar
            # Veri miktarına göre uygun window'lar seç
            # Window boyutu veri uzunluğunun maksimum %20'si kadar olmalı (daha az NaN)
            data_length = len(df)
            
            # Her zaman küçük window'lar ekle (NaN yaratmaz)
            df['sma_10'] = df['close'].rolling(window=min(10, data_length // 2)).mean()
            df['sma_20'] = df['close'].rolling(window=min(20, data_length // 2)).mean()
            
            # Büyük window'ları sadece yeterli veri varsa ekle
            if data_length >= 250:
                df['sma_50'] = df['close'].rolling(window=50).mean()
                df['sma_200'] = df['close'].rolling(window=200).mean()
            elif data_length >= 100:
                df['sma_50'] = df['close'].rolling(window=min(50, data_length // 3)).mean()
                # sma_200 için yeterli veri yok, ekleme
            
            # EMA (Exponential Moving Average) - Daha hassas
            df['ema_12'] = df['close'].ewm(span=12, adjust=False).mean()
            df['ema_26'] = df['close'].ewm(span=26, adjust=False).mean()
            
            # Bollinger Bands
            bb_upper, bb_middle, bb_lower = FeatureService._calculate_bollinger_bands(df['close'])
            df['bb_upper'] = bb_upper
            df['bb_middle'] = bb_middle
            df['bb_lower'] = bb_lower
            
            # Ek feature'lar (momentum ve volatility)
            # Price change (günlük değişim)
            df['price_change'] = df['close'].pct_change()
            
            # Volatility (rolling standard deviation)
            df['volatility'] = df['price_change'].rolling(window=20).std()
            
            # Momentum (fiyatın son N günde ne kadar değiştiği)
            df['momentum_5'] = df['close'].pct_change(periods=5)
            df['momentum_10'] = df['close'].pct_change(periods=10)
            
            # Price position in Bollinger Bands (0-1 arası)
            df['bb_position'] = (df['close'] - bb_lower) / (bb_upper - bb_lower)
            
            # RSI seviyesi (0-1 arası normalize)
            df['rsi_normalized'] = df['rsi'] / 100.0
            
            # Volume change
            df['volume_change'] = df['volume'].pct_change()
            
            # High-Low spread (volatilite göstergesi)
            df['hl_spread'] = (df['high'] - df['low']) / df['close']
            
            # Close position in daily range (0-1 arası)
            df['close_position'] = (df['close'] - df['low']) / (df['high'] - df['low'])
            
            # FAZ 1: Lag Features (Geçmiş değerler) - Zaman serisi için çok önemli
            # Fiyat lag'leri
            df['close_lag_1'] = df['close'].shift(1)
            df['close_lag_2'] = df['close'].shift(2)
            df['close_lag_5'] = df['close'].shift(5)
            
            # RSI lag'leri
            df['rsi_lag_1'] = df['rsi'].shift(1)
            
            # Volume lag'leri
            df['volume_lag_1'] = df['volume'].shift(1)
            
            # Price change lag'leri
            df['price_change_lag_1'] = df['price_change'].shift(1)
            
            # FAZ 1: Rolling Statistics (Zaman penceresi istatistikleri)
            # Rolling mean (son 5, 10, 20 gün ortalaması)
            df['close_rolling_mean_5'] = df['close'].rolling(window=5).mean()
            df['close_rolling_mean_10'] = df['close'].rolling(window=10).mean()
            df['close_rolling_mean_20'] = df['close'].rolling(window=20).mean()
            
            # Rolling std (volatilite)
            df['close_rolling_std_5'] = df['close'].rolling(window=5).std()
            df['close_rolling_std_10'] = df['close'].rolling(window=10).std()
            
            # Rolling max/min (destek/direnç seviyeleri)
            df['close_rolling_max_20'] = df['close'].rolling(window=20).max()
            df['close_rolling_min_20'] = df['close'].rolling(window=20).min()
            
            # Price position in rolling range
            df['price_vs_rolling_max'] = df['close'] / df['close_rolling_max_20']
            df['price_vs_rolling_min'] = df['close'] / df['close_rolling_min_20']
            
            # Sonsuz değerleri temizle (bölme işlemlerinden kaynaklanabilir)
            df = df.replace([np.inf, -np.inf], np.nan)
            
            # NaN değerleri akıllıca temizle
            # Tüm satırı silmek yerine, sadece kritik sütunları kontrol et
            # Close fiyatı mutlaka olmalı, diğerleri NaN olabilir
            critical_columns = ['close', 'date']
            df = df.dropna(subset=critical_columns)
            
            # Feature sütunlarındaki NaN'ları forward fill ile doldur (son değeri kullan)
            # Bu şekilde rolling window'ların başında oluşan NaN'lar doldurulur
            feature_columns = [col for col in df.columns if col not in critical_columns]
            df[feature_columns] = df[feature_columns].ffill()
            
            # Hala NaN varsa backward fill ile doldur (ilk değerleri doldurmak için)
            df[feature_columns] = df[feature_columns].bfill()
            
            # Eğer hala NaN'lar varsa (tüm sütun NaN ise), o satırı sil
            df = df.dropna(how='all')
            
            # Sonuç veri sayısını logla
            final_count = len(df)
            lost_count = initial_count - final_count
            print(f"✅ Feature engineering sonuç: {final_count} satır (Kayıp: {lost_count} satır, %{lost_count/initial_count*100:.1f})")
            
            return df
            
        except Exception as e:
            raise DataProcessingError(
                f"Feature oluşturma hatası: {str(e)}"
            ) from e
    
    @staticmethod
    def create_target(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Target değişkenini oluşturur ve feature/target ayrımı yapar.
        
        Target: (Close.shift(-1) > Close).astype(int)
        Yani bugünkü indikatörler, yarınki yönü tahmin eder.
        
        Args:
            df: Feature'ları içeren DataFrame
            
        Returns:
            Tuple[DataFrame, Series]: X (features) ve y (target)
            
        Raises:
            DataProcessingError: Target oluşturma hatası durumunda
        """
        try:
            df = df.copy()
            
            # Başlangıç veri sayısını logla
            initial_count = len(df)
            print(f"🎯 Target oluşturma başlangıç: {initial_count} satır")
            
            # Target oluştur: Yarınki fiyat bugünkü fiyattan yüksek mi?
            df['target'] = (df['close'].shift(-1) > df['close']).astype(int)
            
            # Sadece target sütunundaki NaN'ları temizle (son satır için)
            # Diğer feature'lardaki NaN'lar zaten create_features'da temizlendi
            df = df.dropna(subset=['target'])
            
            if df.empty:
                raise DataProcessingError(
                    "Target oluşturulduktan sonra veri kalmadı"
                )
            
            # Feature sütunlarını seç (target ve date hariç)
            feature_columns = [
                # Teknik indikatörler
                'rsi', 'rsi_normalized', 'rsi_lag_1',
                'macd', 'macd_signal', 'macd_hist',
                'sma_10', 'sma_20', 'sma_50', 'sma_200',  # Dinamik SMA'lar
                'ema_12', 'ema_26',  # EMA'lar
                'bb_upper', 'bb_middle', 'bb_lower', 'bb_position',
                # Fiyat verileri
                'close', 'open', 'high', 'low',
                'close_lag_1', 'close_lag_2', 'close_lag_5',  # Lag features
                # Momentum ve volatility
                'price_change', 'price_change_lag_1', 'volatility', 
                'momentum_5', 'momentum_10',
                'hl_spread', 'close_position',
                # Rolling statistics
                'close_rolling_mean_5', 'close_rolling_mean_10', 'close_rolling_mean_20',
                'close_rolling_std_5', 'close_rolling_std_10',
                'close_rolling_max_20', 'close_rolling_min_20',
                'price_vs_rolling_max', 'price_vs_rolling_min',
                # Volume
                'volume', 'volume_change', 'volume_lag_1'
            ]
            
            # Sadece mevcut sütunları seç
            available_features = [col for col in feature_columns if col in df.columns]
            
            if not available_features:
                raise DataProcessingError("Hiç feature sütunu bulunamadı")
            
            X = df[available_features]
            y = df['target']
            
            # Sonuç veri sayısını logla
            final_count = len(X)
            lost_count = initial_count - final_count
            print(f"✅ Target oluşturma sonuç: {final_count} satır (Kayıp: {lost_count} satır, %{lost_count/initial_count*100:.1f})")
            print(f"📈 Kullanılabilir feature sayısı: {len(available_features)}")
            
            return X, y
            
        except Exception as e:
            if isinstance(e, DataProcessingError):
                raise
            raise DataProcessingError(
                f"Target oluşturma hatası: {str(e)}"
            ) from e

