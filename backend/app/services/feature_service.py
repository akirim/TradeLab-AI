"""Feature engineering service using pandas and numpy."""

import pandas as pd
import numpy as np
from typing import Tuple
from ..utils.exceptions import DataProcessingError


class FeatureService:
    """Service for feature engineering."""
    
    @staticmethod
    def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
        """
        Sıfıra bölme hatasını önleyen güvenli bölme işlemi.
        
        Args:
            numerator: Pay
            denominator: Payda
            
        Returns:
            pd.Series: Bölme sonucu (sıfır payda yerine NaN)
        """
        denominator = denominator.replace(0, np.nan)
        return numerator / denominator
    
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
    def _calculate_stochastic(high: pd.Series, low: pd.Series, close: pd.Series, k_period: int = 14, d_period: int = 3) -> Tuple[pd.Series, pd.Series]:
        """Stochastic Oscillator hesaplar."""
        lowest_low = low.rolling(window=k_period).min()
        highest_high = high.rolling(window=k_period).max()
        # Sıfıra bölme hatasını önle
        denominator = highest_high - lowest_low
        k_percent = 100 * FeatureService._safe_divide(close - lowest_low, denominator)
        d_percent = k_percent.rolling(window=d_period).mean()
        return k_percent, d_percent
    
    @staticmethod
    def _calculate_williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Williams %R hesaplar."""
        highest_high = high.rolling(window=period).max()
        lowest_low = low.rolling(window=period).min()
        # Sıfıra bölme hatasını önle
        denominator = highest_high - lowest_low
        wr = -100 * FeatureService._safe_divide(highest_high - close, denominator)
        return wr
    
    @staticmethod
    def _calculate_adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """ADX (Average Directional Index) hesaplar - trend gücü."""
        # True Range
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        # DataFrame oluştur ve max al
        tr_df = pd.DataFrame({'tr1': tr1, 'tr2': tr2, 'tr3': tr3})
        tr = tr_df.max(axis=1)
        
        # Directional Movement
        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm = plus_dm.where(plus_dm > 0, 0)
        minus_dm = minus_dm.where(minus_dm > 0, 0)
        
        # Smoothed values
        atr = tr.rolling(window=period).mean()
        # Sıfıra bölme hatasını önle
        plus_di = 100 * FeatureService._safe_divide(plus_dm.rolling(window=period).mean(), atr)
        minus_di = 100 * FeatureService._safe_divide(minus_dm.rolling(window=period).mean(), atr)
        
        # ADX - sıfıra bölme hatasını önle
        di_sum = plus_di + minus_di
        dx = 100 * FeatureService._safe_divide(abs(plus_di - minus_di), di_sum)
        adx = dx.rolling(window=period).mean()
        
        return adx
    
    @staticmethod
    def _calculate_parkinson_volatility(high: pd.Series, low: pd.Series, window: int = 20) -> pd.Series:
        """
        Parkinson Volatility hesaplar (High-Low based volatility estimator).
        
        FinRL ve profesyonel finansal ML'de kullanılan, gün içi volatiliteyi
        daha iyi yakalayan bir ölçüm. Close price yerine High-Low aralığını kullanır.
        
        Args:
            high: Yüksek fiyat serisi
            low: Düşük fiyat serisi
            window: Rolling window boyutu
            
        Returns:
            pd.Series: Parkinson Volatility değerleri
        """
        # Parkinson Volatility = sqrt((1/(4*ln(2))) * mean((ln(H/L))^2))
        # Daha basit versiyon: sqrt(mean((ln(H/L))^2))
        hl_ratio = np.log(high / low)
        parkinson_vol = np.sqrt(hl_ratio.rolling(window=window).mean())
        return parkinson_vol
    
    @staticmethod
    def _detect_outliers(df: pd.DataFrame, columns: list, z_threshold: float = 3.0) -> pd.Series:
        """
        Z-score tabanlı outlier detection.
        
        Args:
            df: DataFrame
            columns: Kontrol edilecek sütunlar
            z_threshold: Z-score eşiği (varsayılan: 3.0 = 3 sigma)
            
        Returns:
            pd.Series: Outlier olan satırları True olarak işaretler
        """
        outlier_mask = pd.Series(False, index=df.index)
        
        for col in columns:
            if col not in df.columns:
                continue
            
            # Z-score hesapla
            mean = df[col].mean()
            std = df[col].std()
            
            # Sıfıra bölme hatasını önle
            if std == 0 or pd.isna(std):
                continue
            
            z_scores = np.abs((df[col] - mean) / std)
            outlier_mask |= (z_scores > z_threshold)
        
        return outlier_mask
    
    @staticmethod
    def _calculate_zscore(series: pd.Series, window: int = 20) -> pd.Series:
        """
        Rolling Z-Score hesaplar (hisseden bağımsız normalizasyon).
        
        Args:
            series: Hesaplanacak seri
            window: Rolling window boyutu
            
        Returns:
            pd.Series: Z-Score değerleri
        """
        rolling_mean = series.rolling(window=window).mean()
        rolling_std = series.rolling(window=window).std()
        # Sıfıra bölme hatasını önle
        rolling_std = rolling_std.replace(0, np.nan)
        zscore = (series - rolling_mean) / rolling_std
        return zscore
    
    @staticmethod
    def _calculate_percentile_rank(series: pd.Series, window: int = 252) -> pd.Series:
        """
        Percentile rank hesaplar (trend rejimi - hissenin kendi geçmişine göre durumu).
        
        Örn: RSI = 70, son 252 günlük RSI'ların %90'ından büyükse → percentile_rank = 0.90
        Bu, "aşırı alım bölgesinde" anlamına gelir.
        
        Args:
            series: Hesaplanacak seri
            window: Rolling window boyutu (varsayılan: 252 = 1 yıl)
            
        Returns:
            pd.Series: Percentile rank değerleri (0-1 arası)
        """
        percentile_rank = pd.Series(index=series.index, dtype=float)
        
        for i in range(len(series)):
            if i < window - 1:
                percentile_rank.iloc[i] = np.nan
            else:
                window_data = series.iloc[i - window + 1:i + 1]
                current_value = window_data.iloc[-1]
                historical_values = window_data.iloc[:-1]
                
                if len(historical_values) == 0 or pd.isna(current_value):
                    percentile_rank.iloc[i] = np.nan
                else:
                    # Kaç tane geçmiş değerden büyük?
                    rank = (current_value > historical_values).sum() / len(historical_values)
                    percentile_rank.iloc[i] = rank
        
        return percentile_rank
    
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
            sma_10 = df['close'].rolling(window=min(10, data_length // 2)).mean()
            sma_20 = df['close'].rolling(window=min(20, data_length // 2)).mean()
            
            # Büyük window'ları sadece yeterli veri varsa ekle
            sma_50 = None
            sma_200 = None
            if data_length >= 250:
                sma_50 = df['close'].rolling(window=50).mean()
                sma_200 = df['close'].rolling(window=200).mean()
            elif data_length >= 100:
                sma_50 = df['close'].rolling(window=min(50, data_length // 3)).mean()
            
            # EMA (Exponential Moving Average) - Daha hassas
            ema_12 = df['close'].ewm(span=12, adjust=False).mean()
            ema_26 = df['close'].ewm(span=26, adjust=False).mean()
            
            # YENİ: Oransal Feature'lar (Hisseden Bağımsız)
            # SMA Ratio'lar: (Close - SMA) / SMA → Fiyat SMA'nın ne kadar üstünde/altında?
            df['price_to_sma10_ratio'] = FeatureService._safe_divide(df['close'] - sma_10, sma_10)
            df['price_to_sma20_ratio'] = FeatureService._safe_divide(df['close'] - sma_20, sma_20)
            if sma_50 is not None:
                df['price_to_sma50_ratio'] = FeatureService._safe_divide(df['close'] - sma_50, sma_50)
            if sma_200 is not None:
                df['price_to_sma200_ratio'] = FeatureService._safe_divide(df['close'] - sma_200, sma_200)
            
            # EMA Ratio'lar
            df['price_to_ema12_ratio'] = FeatureService._safe_divide(df['close'] - ema_12, ema_12)
            df['price_to_ema26_ratio'] = FeatureService._safe_divide(df['close'] - ema_26, ema_26)
            
            # Bollinger Bands
            bb_upper, bb_middle, bb_lower = FeatureService._calculate_bollinger_bands(df['close'])
            # YENİ: BB Width (Bollinger Bands genişliği - volatilite göstergesi)
            bb_range = bb_upper - bb_lower
            df['bb_width'] = FeatureService._safe_divide(bb_range, bb_middle)  # (Upper - Lower) / Middle
            # BB Position (zaten var, korunuyor)
            df['bb_position'] = FeatureService._safe_divide(df['close'] - bb_lower, bb_range)
            
            # Ek feature'lar (momentum ve volatility)
            # Price change (günlük değişim) - mevcut, korunuyor
            df['price_change'] = df['close'].pct_change()
            
            # YENİ: Log Returns (FinRL yaklaşımı - finansal veriler için daha iyi normalizasyon)
            # Log returns, fiyat seviyesinden bağımsız normalize eder ve matematiksel olarak daha tutarlıdır
            df['log_return'] = np.log(df['close'] / df['close'].shift(1))
            
            # Volatility (rolling standard deviation) - mevcut, korunuyor
            df['volatility'] = df['price_change'].rolling(window=20).std()
            
            # YENİ: Log Return based Volatility (daha hassas)
            df['log_volatility'] = df['log_return'].rolling(window=20).std()
            
            # YENİ: Parkinson Volatility (High-Low based - gün içi volatiliteyi daha iyi yakalar)
            df['parkinson_volatility'] = FeatureService._calculate_parkinson_volatility(
                df['high'], df['low'], window=20
            )
            
            # Momentum (fiyatın son N günde ne kadar değiştiği)
            df['momentum_5'] = df['close'].pct_change(periods=5)
            df['momentum_10'] = df['close'].pct_change(periods=10)
            
            # RSI seviyesi (0-1 arası normalize) - korunuyor ama z-score daha önemli
            df['rsi_normalized'] = df['rsi'] / 100.0
            
            # Volume change
            df['volume_change'] = df['volume'].pct_change()
            
            # High-Low spread (volatilite göstergesi)
            df['hl_spread'] = (df['high'] - df['low']) / df['close']
            
            # Close position in daily range (0-1 arası)
            daily_range = df['high'] - df['low']
            df['close_position'] = FeatureService._safe_divide(df['close'] - df['low'], daily_range)
            
            # YENİ: Stochastic Oscillator (momentum indikatörü)
            stoch_k, stoch_d = FeatureService._calculate_stochastic(df['high'], df['low'], df['close'])
            df['stoch_k'] = stoch_k
            df['stoch_d'] = stoch_d
            df['stoch_k_normalized'] = stoch_k / 100.0
            
            # YENİ: Williams %R (momentum indikatörü)
            df['williams_r'] = FeatureService._calculate_williams_r(df['high'], df['low'], df['close'])
            df['williams_r_normalized'] = df['williams_r'] / -100.0  # Normalize (0-1 arası)
            
            # YENİ: ADX (trend gücü indikatörü)
            df['adx'] = FeatureService._calculate_adx(df['high'], df['low'], df['close'])
            df['adx_normalized'] = df['adx'] / 100.0  # Normalize (0-1 arası)
            
            # YENİ: Z-Score Normalizasyonu (Hisseden Bağımsız - Son 20 günlük)
            # RSI, MACD, Stochastic gibi indikatörlerin kendi volatilitesine göre normalize edilmesi
            df['rsi_zscore'] = FeatureService._calculate_zscore(df['rsi'], window=20)
            df['macd_zscore'] = FeatureService._calculate_zscore(df['macd'], window=20)
            df['macd_signal_zscore'] = FeatureService._calculate_zscore(df['macd_signal'], window=20)
            df['stoch_k_zscore'] = FeatureService._calculate_zscore(df['stoch_k'], window=20)
            df['williams_r_zscore'] = FeatureService._calculate_zscore(df['williams_r'], window=20)
            df['adx_zscore'] = FeatureService._calculate_zscore(df['adx'], window=20)
            
            # YENİ: Percentile Rank (Trend Rejimi - Hissenin Kendi Geçmişine Göre Durumu)
            # Son 252 günlük (1 yıl) veriye göre percentile rank hesapla
            # Eğer yeterli veri yoksa, mevcut veri kadar kullan
            percentile_window = min(252, data_length - 1) if data_length > 50 else 50
            
            if percentile_window >= 50:  # En az 50 gün veri gerekli
                df['rsi_percentile_rank'] = FeatureService._calculate_percentile_rank(df['rsi'], window=percentile_window)
                df['macd_percentile_rank'] = FeatureService._calculate_percentile_rank(df['macd'], window=percentile_window)
                df['stoch_k_percentile_rank'] = FeatureService._calculate_percentile_rank(df['stoch_k'], window=percentile_window)
                print(f"📊 Percentile rank hesaplandı (window: {percentile_window} gün)")
            else:
                print(f"⚠️  Percentile rank için yeterli veri yok (gerekli: 50, mevcut: {data_length})")
            
            # YENİ: ATR (Average True Range) - Volatilite göstergesi
            # ADX hesaplamasında zaten ATR hesaplanıyor, onu kullan
            tr1 = df['high'] - df['low']
            tr2 = abs(df['high'] - df['close'].shift(1))
            tr3 = abs(df['low'] - df['close'].shift(1))
            tr_df = pd.DataFrame({'tr1': tr1, 'tr2': tr2, 'tr3': tr3})
            tr = tr_df.max(axis=1)
            atr = tr.rolling(window=14).mean()  # 14 günlük ATR
            # YENİ: ATR Percentage (hisseden bağımsız - volatilite oranı)
            df['atr_percentage'] = FeatureService._safe_divide(atr, df['close'])  # ATR / Close
            
            # YENİ: Volume-weighted features (oransal olarak)
            volume_sum = df['volume'].rolling(window=20).sum()
            price_volume_sum = (df['close'] * df['volume']).rolling(window=20).sum()
            vwap = FeatureService._safe_divide(price_volume_sum, volume_sum)
            # YENİ: VWAP Ratio (hisseden bağımsız)
            df['price_to_vwap_ratio'] = FeatureService._safe_divide(df['close'] - vwap, vwap)  # (Close - VWAP) / VWAP
            
            # YENİ: Trend strength indicators
            df['trend_strength_5'] = abs(df['close'].pct_change(periods=5))
            df['trend_strength_10'] = abs(df['close'].pct_change(periods=10))
            df['trend_direction_5'] = np.sign(df['close'].pct_change(periods=5))  # -1, 0, 1
            df['trend_direction_10'] = np.sign(df['close'].pct_change(periods=10))
            
            # YENİ: Support/Resistance levels (oransal olarak)
            resistance_level = df['high'].rolling(window=20).max()
            support_level = df['low'].rolling(window=20).min()
            # YENİ: Distance to Resistance/Support Ratio (hisseden bağımsız)
            df['distance_to_resistance_ratio'] = FeatureService._safe_divide(resistance_level - df['close'], df['close'])
            df['distance_to_support_ratio'] = FeatureService._safe_divide(df['close'] - support_level, df['close'])
            
            # YENİ: Feature interactions (önemli kombinasyonlar)
            df['rsi_macd_interaction'] = df['rsi_normalized'] * (df['macd'] > df['macd_signal']).astype(int)
            df['volume_price_interaction'] = df['volume_change'] * df['price_change']
            df['bb_rsi_interaction'] = df['bb_position'] * df['rsi_normalized']
            
            # YENİ: Lag Features (Geçmiş değerler) - Sadece normalize edilmiş indikatörler için
            # RSI lag'leri
            df['rsi_lag_1'] = df['rsi'].shift(1)
            
            # YENİ: Momentum değişimi (trend değişimlerini yakalamak için)
            # RSI momentum: RSI'nın günlük değişimi
            df['rsi_momentum'] = df['rsi'] - df['rsi_lag_1']
            # MACD momentum: MACD'nin günlük değişimi
            df['macd_momentum'] = df['macd'] - df['macd'].shift(1)
            # MACD signal momentum
            df['macd_signal_momentum'] = df['macd_signal'] - df['macd_signal'].shift(1)
            
            # Volume lag'leri (volume zaten normalize edilmiş - volume_change)
            df['volume_lag_1'] = df['volume'].shift(1)
            
            # Price change lag'leri (price_change zaten oransal - pct_change)
            df['price_change_lag_1'] = df['price_change'].shift(1)
            
            # Sonsuz değerleri temizle (bölme işlemlerinden kaynaklanabilir)
            df = df.replace([np.inf, -np.inf], np.nan)
            
            # YENİ: Outlier Detection ve Temizleme (FinRL yaklaşımı - gürültüyü azaltır)
            # Aşırı volatilite günlerini (flash crash, haber patlaması) filtrele
            outlier_columns = ['close', 'price_change', 'log_return', 'volume']
            available_outlier_cols = [col for col in outlier_columns if col in df.columns]
            
            if available_outlier_cols:
                outlier_mask = FeatureService._detect_outliers(df, available_outlier_cols, z_threshold=3.5)
                outlier_count = outlier_mask.sum()
                if outlier_count > 0:
                    outlier_pct = (outlier_count / len(df)) * 100
                    print(f"🔍 Outlier detection: {outlier_count} satır tespit edildi (%{outlier_pct:.1f})")
                    # Outlier'ları NaN yap (silme, sadece işaretle)
                    df.loc[outlier_mask, available_outlier_cols] = np.nan
            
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
            
            # Target oluştur - İYİLEŞTİRİLMİŞ: Freqtrade yaklaşımı - Komisyon + Minimum Kâr hesabı
            # Sadece komisyonu karşılayacak ve net kâr sağlayacak fırsatları hedefle
            future_price = df['close'].shift(-1)
            price_change_pct = (future_price - df['close']) / df['close']
            
            # BASİT VE ETKİLİ: Target threshold - Volatiliteye göre dinamik ama basit
            # Volatilite hesapla
            volatility = price_change_pct.std()
            
            # Basit ve dengeli threshold: Volatiliteye göre ayarla
            # Düşük volatilitede daha düşük threshold (daha fazla fırsat)
            # Yüksek volatilitede daha yüksek threshold (risk primi)
            if volatility < 0.015:  # %1.5'ten az volatilite (çok düşük)
                min_return_threshold = 0.005  # %0.5 (çok düşük, daha fazla fırsat)
            elif volatility < 0.025:  # %2.5'ten az volatilite (düşük)
                min_return_threshold = 0.007  # %0.7
            elif volatility < 0.035:  # %3.5'ten az volatilite (orta)
                min_return_threshold = 0.010  # %1.0
            else:  # Yüksek volatilite
                min_return_threshold = 0.015  # %1.5 (risk primi)
            
            df['target'] = (price_change_pct >= min_return_threshold).astype(int)
            
            # Bilgilendirme logları
            print(f"📊 Volatilite: {volatility*100:.2f}%")
            print(f"🎯 Basit Hedef Threshold: %{min_return_threshold*100:.2f} (Volatiliteye göre dinamik)")
            print(f"💡 Basit Yaklaşım: Model öğrenmeye odaklı, daha dengeli target distribution")
            
            # Son satırı at (gelecek fiyat yok)
            initial_target_count = len(df)
            df = df.dropna(subset=['target', 'close'])
            filtered_count = initial_target_count - len(df)
            print(f"🔍 Filtrelendi: {filtered_count} satır atıldı (%{filtered_count/initial_target_count*100:.1f})")
            
            if df.empty:
                raise DataProcessingError(
                    "Target oluşturulduktan sonra veri kalmadı"
                )
            
            # Target distribution'ı logla
            target_counts = df['target'].value_counts()
            neg_count = int(target_counts.get(0, 0))
            pos_count = int(target_counts.get(1, 0))
            total_count = len(df)
            neg_ratio = neg_count / total_count if total_count > 0 else 0
            pos_ratio = pos_count / total_count if total_count > 0 else 0
            print(f"📊 Target distribution: Negatif={neg_count} ({neg_ratio:.1%}), Pozitif={pos_count} ({pos_ratio:.1%})")
            
            # Class imbalance kontrolü
            if neg_count > 0 and pos_count > 0:
                imbalance_ratio = neg_count / pos_count
                if imbalance_ratio > 2.0 or imbalance_ratio < 0.5:
                    print(f"⚠️  Class imbalance tespit edildi (Ratio: {imbalance_ratio:.2f})")
            
            # Target'ı normal int'e çevir
            df['target'] = df['target'].astype(int)
            
            # Feature sütunlarını seç (target ve date hariç) - HİSSEDEN BAĞIMSIZ (AGNOSTIC)
            # Ham fiyat feature'ları kaldırıldı, sadece oransal/normalize edilmiş feature'lar kullanılıyor
            feature_columns = [
                # YENİ: Oransal Feature'lar (Hisseden Bağımsız)
                'price_to_sma10_ratio',  # Fiyat SMA10'a göre pozisyonu
                'price_to_sma20_ratio',  # Fiyat SMA20'ye göre pozisyonu
                'price_to_sma50_ratio',  # Fiyat SMA50'ye göre pozisyonu (varsa)
                'price_to_sma200_ratio',  # Fiyat SMA200'e göre pozisyonu (varsa)
                'price_to_ema12_ratio',  # Fiyat EMA12'ye göre pozisyonu
                'price_to_ema26_ratio',  # Fiyat EMA26'ya göre pozisyonu
                'bb_width',  # Bollinger Bands genişliği (volatilite göstergesi)
                'bb_position',  # Bollinger Bands pozisyonu (0-1 arası)
                'atr_percentage',  # ATR / Close (volatilite oranı)
                'price_to_vwap_ratio',  # Fiyat VWAP'a göre pozisyonu
                'distance_to_resistance_ratio',  # Direnç seviyesine uzaklık (oransal)
                'distance_to_support_ratio',  # Destek seviyesine uzaklık (oransal)
                
                # YENİ: Z-Score Feature'ları (Hisseden Bağımsız - Son 20 günlük)
                'rsi_zscore',  # RSI Z-Score (hissenin kendi volatilitesine göre)
                'macd_zscore',  # MACD Z-Score
                'macd_signal_zscore',  # MACD Signal Z-Score
                'stoch_k_zscore',  # Stochastic K Z-Score
                'williams_r_zscore',  # Williams %R Z-Score
                'adx_zscore',  # ADX Z-Score
                
                # YENİ: Percentile Rank Feature'ları (Trend Rejimi)
                'rsi_percentile_rank',  # RSI percentile rank (aşırı alım/satım bölgesi)
                'macd_percentile_rank',  # MACD percentile rank
                'stoch_k_percentile_rank',  # Stochastic K percentile rank
                
                # Temel normalize edilmiş indikatörler (korunuyor)
                'rsi_normalized',  # RSI (0-1 arası)
                'macd', 'macd_signal',  # MACD (ham değerler ama z-score ile birlikte kullanılabilir)
                'macd_hist',  # MACD Histogram
                'stoch_k_normalized',  # Stochastic K (0-1 arası)
                'williams_r_normalized',  # Williams %R (0-1 arası)
                'adx_normalized',  # ADX (0-1 arası)
                
                # Momentum ve volatilite (zaten oransal)
                'price_change',  # Günlük değişim (pct_change - oransal)
                'log_return',  # Log returns (FinRL yaklaşımı - fiyat seviyesinden bağımsız)
                'volatility',  # Volatilite (price_change based)
                'log_volatility',  # Log return based volatility
                'parkinson_volatility',  # Parkinson Volatility (High-Low based)
                'momentum_5',  # Momentum (5 günlük - oransal)
                'momentum_10',  # Momentum (10 günlük - oransal)
                
                # Momentum değişimi (trend değişimlerini yakalamak için)
                'rsi_momentum',  # RSI momentum değişimi
                'macd_momentum',  # MACD momentum değişimi
                'macd_signal_momentum',  # MACD signal momentum değişimi
                
                # Fiyat pozisyonları (zaten normalize edilmiş)
                'close_position',  # Günlük range içindeki pozisyon (0-1 arası)
                'hl_spread',  # High-Low spread (oransal - volatilite göstergesi)
                
                # Volume (normalize edilmiş)
                'volume_change',  # Volume değişimi (oransal)
                
                # Trend göstergeleri
                'trend_direction_5',  # Trend yönü (5 günlük - -1, 0, 1)
                'trend_strength_5',  # Trend gücü (5 günlük - mutlak değer)
                
                # Lag features (sadece normalize edilmiş olanlar)
                'rsi_lag_1',  # RSI lag 1
                'price_change_lag_1',  # Price change lag 1 (oransal)
                'volume_lag_1',  # Volume lag 1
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

