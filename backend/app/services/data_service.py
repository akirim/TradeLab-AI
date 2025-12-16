"""Data fetching service using yfinance with fallback to yahooquery."""

import pandas as pd
import requests
from datetime import datetime, timedelta
from typing import Literal
from ..utils.exceptions import DataFetchError

# yfinance'i import et
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False

# yahooquery'i import et (alternatif)
try:
    from yahooquery import Ticker as YahooQueryTicker
    YAHOOQUERY_AVAILABLE = True
except ImportError:
    YAHOOQUERY_AVAILABLE = False


class DataService:
    """Service for fetching stock market data."""
    
    @staticmethod
    def fetch_stock_data(
        symbol: str,
        period: Literal["1y", "2y", "5y", "max"]
    ) -> pd.DataFrame:
        """
        Borsa verilerini yfinance ile çeker.
        
        Args:
            symbol: Borsa sembolü (örn: THYAO.IS)
            period: Veri aralığı (1y, 2y, 5y, max)
            
        Returns:
            DataFrame: OHLCV verileri
            
        Raises:
            DataFetchError: Veri çekme hatası durumunda
        """
        try:
            df = None
            
            # Period'u start ve end tarihlerine çevir (daha güvenilir)
            end_date = datetime.now()
            if period == "1y":
                start_date = end_date - timedelta(days=365)
            elif period == "2y":
                start_date = end_date - timedelta(days=730)
            elif period == "5y":
                start_date = end_date - timedelta(days=1825)
            else:  # max
                start_date = None
            
            # Yöntem 1: yahooquery ile dene (daha güvenilir)
            if YAHOOQUERY_AVAILABLE:
                try:
                    print(f"📡 yahooquery kullanılarak veri çekiliyor... ({symbol})")
                    ticker = YahooQueryTicker(symbol)
                    # start ve end tarihleri ile günlük veri çek (daha güvenilir)
                    if start_date:
                        hist = ticker.history(start=start_date.strftime('%Y-%m-%d'), 
                                            end=end_date.strftime('%Y-%m-%d'), 
                                            interval='1d')
                    else:
                        # max için period kullan
                        hist = ticker.history(period='max', interval='1d')
                    if hist is not None and not hist.empty:
                        print(f"✅ yahooquery başarılı!")
                        df = hist.copy()
                        # yahooquery'in döndürdüğü formatı kontrol et
                        if isinstance(df.index, pd.DatetimeIndex):
                            df = df.reset_index()
                        df.columns = df.columns.str.lower()
                        # Tarih sütununu bul ve düzenle
                        if 'date' not in df.columns:
                            date_cols = [col for col in df.columns if 'date' in col.lower() or str(df[col].dtype).startswith('datetime')]
                            if date_cols:
                                df.rename(columns={date_cols[0]: 'date'}, inplace=True)
                            elif len(df.columns) > 0:
                                # İlk sütun tarih olabilir
                                first_col = df.columns[0]
                                if df[first_col].dtype == 'datetime64[ns]':
                                    df.rename(columns={first_col: 'date'}, inplace=True)
                except Exception as e:
                    print(f"⚠️  yahooquery hatası: {e}")
                    df = None
            
            # Yöntem 2: yfinance ile dene
            if df is None or (hasattr(df, 'empty') and df.empty):
                if YFINANCE_AVAILABLE:
                    try:
                        print(f"📡 yahooquery başarısız, yfinance kullanılıyor... ({symbol})")
                        # yfinance için özel session ayarları
                        session = requests.Session()
                        session.headers.update({
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                            'Accept-Language': 'en-US,en;q=0.9',
                        })
                        
                        ticker = yf.Ticker(symbol, session=session)
                        # start ve end tarihleri ile günlük veri çek (daha güvenilir)
                        if start_date:
                            df = ticker.history(start=start_date, end=end_date, interval='1d', timeout=30, actions=False, auto_adjust=True)
                        else:
                            # max için period kullan
                            df = ticker.history(period='max', interval='1d', timeout=30, actions=False, auto_adjust=True)
                        
                        if df is not None and not df.empty:
                            print(f"✅ yfinance başarılı!")
                            df.reset_index(inplace=True)
                            df.columns = df.columns.str.lower()
                    except Exception as e:
                        print(f"⚠️  yfinance hatası: {e}")
                else:
                    raise DataFetchError("Ne yfinance ne de yahooquery yüklü!")
            
            if df is None or df.empty:
                raise DataFetchError(
                    f"'{symbol}' için veri bulunamadı. "
                    f"Lütfen sembol adını kontrol edin.\n\n"
                    f"Örnek semboller:\n"
                    f"- ABD: AAPL, MSFT, GOOGL, TSLA\n"
                    f"- Türkiye: THYAO.IS, AKBNK.IS, GARAN.IS"
                )
            
            # Veri sayısını logla (debug için)
            print(f"📊 Çekilen veri sayısı ({symbol}, {period}): {len(df)} satır")
            
            # Tarih index'ini sıfırla ve sütun adlarını küçük harfe çevir (eğer yapılmadıysa)
            if 'date' not in df.columns or df.index.name == 'date':
                df.reset_index(inplace=True)
            if not all(col.islower() for col in df.columns):
                df.columns = df.columns.str.lower()
            
            # Gerekli sütunları kontrol et
            required_columns = ['date', 'close']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise DataFetchError(
                    f"Eksik sütunlar: {', '.join(missing_columns)}"
                )
            
            return df
            
        except Exception as e:
            if isinstance(e, DataFetchError):
                raise
            raise DataFetchError(
                f"Veri çekme hatası ({symbol}): {str(e)}\n\n"
                f"Olası nedenler:\n"
                f"1. İnternet bağlantısı sorunu\n"
                f"2. Yahoo Finance API'si geçici olarak erişilemiyor\n"
                f"3. Sembol adı yanlış veya geçersiz\n"
                f"4. Firewall/proxy ayarları"
            ) from e

