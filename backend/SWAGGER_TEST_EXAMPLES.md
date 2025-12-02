# Swagger Test Örnekleri - Kopyala Yapıştır

## Swagger UI Adresi
```
http://localhost:8000/docs
```

---

## 1. AAPL (Apple) - Hızlı Test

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

---

## 2. AAPL (Apple) - Uzun Veri Aralığı (5 yıl)

```json
{
  "symbol": "AAPL",
  "period": "5y",
  "n_estimators": 150,
  "max_depth": 4,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

---

## 3. THYAO.IS (Türk Hava Yolları)

```json
{
  "symbol": "THYAO.IS",
  "period": "2y",
  "n_estimators": 100,
  "max_depth": 3,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

---

## 4. MSFT (Microsoft) - Optimize Edilmiş Parametreler

```json
{
  "symbol": "MSFT",
  "period": "2y",
  "n_estimators": 150,
  "max_depth": 4,
  "learning_rate": 0.08,
  "test_size": 0.2
}
```

---

## 5. GOOGL (Google) - Daha Fazla Ağaç

```json
{
  "symbol": "GOOGL",
  "period": "2y",
  "n_estimators": 200,
  "max_depth": 5,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

---

## 6. TSLA (Tesla) - Konservatif Ayarlar

```json
{
  "symbol": "TSLA",
  "period": "2y",
  "n_estimators": 100,
  "max_depth": 3,
  "learning_rate": 0.05,
  "test_size": 0.2
}
```

---

## 7. Türk Hisse Senetleri

### Akbank
```json
{
  "symbol": "AKBNK.IS",
  "period": "2y",
  "n_estimators": 100,
  "max_depth": 3,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

### Garanti BBVA
```json
{
  "symbol": "GARAN.IS",
  "period": "2y",
  "n_estimators": 100,
  "max_depth": 3,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

### BIST 100
```json
{
  "symbol": "XU100.IS",
  "period": "2y",
  "n_estimators": 100,
  "max_depth": 3,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

---

## 8. Maksimum Veri Aralığı Testi

```json
{
  "symbol": "AAPL",
  "period": "max",
  "n_estimators": 200,
  "max_depth": 4,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

---

## 9. Kısa Veri Aralığı (Hızlı Test)

```json
{
  "symbol": "AAPL",
  "period": "1y",
  "n_estimators": 50,
  "max_depth": 3,
  "learning_rate": 0.1,
  "test_size": 0.2
}
```

---

## 10. Yüksek Performans Ayarları

```json
{
  "symbol": "AAPL",
  "period": "5y",
  "n_estimators": 200,
  "max_depth": 5,
  "learning_rate": 0.12,
  "test_size": 0.2
}
```

---

## Swagger'da Nasıl Kullanılır?

1. **Swagger UI'yi açın:** http://localhost:8000/docs

2. **`/train` endpoint'ini bulun** ve tıklayın

3. **"Try it out"** butonuna tıklayın

4. **Request body** kısmını bulun

5. **Yukarıdaki JSON'lardan birini kopyalayıp yapıştırın**

6. **"Execute"** butonuna tıklayın

7. **Sonuçları inceleyin:**
   - `decision`: BUY/SELL/HOLD
   - `probability`: Güven skoru
   - `metrics`: Accuracy, Precision, Recall, F1, ROC-AUC
   - `confusion_matrix`: Karışıklık matrisi
   - `feature_importance`: Özellik önem skorları
   - `graph_data`: Grafik verileri

---

## Önerilen Test Sırası

1. **İlk Test:** AAPL ile hızlı test (1. örnek)
2. **İkinci Test:** THYAO.IS ile test (3. örnek)
3. **Üçüncü Test:** 5 yıllık veri ile (2. örnek)
4. **Son Test:** Maksimum veri ile (8. örnek)

---

## Beklenen Sonuçlar (Optimizasyon Sonrası)

- **Accuracy:** %64-70 arası
- **ROC-AUC:** %62-75 arası
- **F1 Score:** %67-74 arası
- **Decision:** Daha akıllı BUY/SELL/HOLD kararları

**Not:** İlk istek biraz uzun sürebilir (hyperparameter tuning nedeniyle)

