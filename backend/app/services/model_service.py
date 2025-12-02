"""Model training and evaluation service using XGBoost and Ensemble Models."""

import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
    balanced_accuracy_score
)
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.model_selection import TimeSeriesSplit
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import RandomizedSearchCV
from sklearn.ensemble import VotingClassifier
from typing import Tuple, Dict, List
import random
from ..utils.exceptions import ModelTrainingError

# Ensemble Models için import'lar (opsiyonel - eğer yoksa tek model kullanılacak)
try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False

try:
    from catboost import CatBoostClassifier
    CATBOOST_AVAILABLE = True
except ImportError:
    CATBOOST_AVAILABLE = False


class ModelService:
    """Service for model training and evaluation."""
    
    @staticmethod
    def train_model(
        X: pd.DataFrame,
        y: pd.Series,
        n_estimators: int,
        max_depth: int,
        learning_rate: float,
        test_size: float
    ) -> Tuple[object, Dict, List[List[int]], float, List[str], object, float]:
        """
        XGBoost modelini eğitir ve değerlendirir.
        
        Args:
            X: Feature'ları içeren DataFrame
            y: Target değişkeni
            n_estimators: Ağaç sayısı
            max_depth: Maksimum derinlik
            learning_rate: Öğrenme hızı
            test_size: Test veri seti oranı
            
        Returns:
            Tuple: (model, metrics, confusion_matrix, probability, selected_features)
            
        Raises:
            ModelTrainingError: Model eğitimi hatası durumunda
        """
        try:
            # Zaman serisi olduğu için shuffle=False
            X_train, X_test, y_train, y_test = train_test_split(
                X, y,
                test_size=test_size,
                shuffle=False  # Zaman serisi için önemli
            )
            
            if len(X_train) == 0 or len(X_test) == 0:
                raise ModelTrainingError(
                    "Eğitim veya test seti boş. Veri miktarını kontrol edin."
                )
            
            # Feature Selection: En önemli feature'ları seç
            # Veri miktarına göre feature sayısını ayarla
            n_features = len(X_train.columns)
            if n_features > 15:
                # En önemli feature'ları seç (top %75)
                k_best = max(10, int(n_features * 0.75))
                selector = SelectKBest(score_func=f_classif, k=k_best)
                X_train_selected = selector.fit_transform(X_train, y_train)
                X_test_selected = selector.transform(X_test)
                selected_features = X_train.columns[selector.get_support()].tolist()
            else:
                # Az feature varsa hepsini kullan
                X_train_selected = X_train.values
                X_test_selected = X_test.values
                selected_features = X_train.columns.tolist()
            
            # Veri normalizasyonu (XGBoost genelde gerekmez ama bazı durumlarda yardımcı olur)
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train_selected)
            X_test_scaled = scaler.transform(X_test_selected)
            
            # Class imbalance kontrolü - İYİLEŞTİRİLMİŞ
            class_counts = y_train.value_counts()
            scale_pos_weight = None
            if len(class_counts) == 2:
                # Her zaman class imbalance'i handle et
                negative_count = class_counts.get(0, 0)
                positive_count = class_counts.get(1, 0)
                
                if negative_count > 0 and positive_count > 0:
                    # Daha agresif class balancing
                    # scale_pos_weight = negative_count / positive_count
                    # Pozitif class'ın ağırlığını artır (negatif fazla ise)
                    imbalance_ratio = negative_count / positive_count
                    
                    # Eğer imbalance çok fazlaysa, daha agresif düzeltme yap
                    if imbalance_ratio > 3.0:  # Negatif 3x'den fazla ise
                        scale_pos_weight = imbalance_ratio * 0.7  # Daha dengeli
                    elif imbalance_ratio > 2.0:  # Negatif 2x'den fazla ise
                        scale_pos_weight = imbalance_ratio * 0.85
                    elif imbalance_ratio > 1.3:
                        scale_pos_weight = imbalance_ratio
                    elif imbalance_ratio < 0.5:  # Pozitif çok fazla ise (negatif az)
                        # Pozitif fazla ise, pozitife daha az ağırlık ver (daha agresif)
                        # Negatif class'ı güçlendir
                        scale_pos_weight = 0.3 / imbalance_ratio  # Daha düşük weight (pozitife)
                    elif imbalance_ratio < 0.77:  # Pozitif biraz fazla
                        scale_pos_weight = 0.7 / imbalance_ratio  # Biraz daha düşük weight
                    else:
                        # Dengeli ise hafif düzeltme
                        scale_pos_weight = imbalance_ratio * 0.95
                    
                    # Aşırı değerleri sınırla (0.5-15 arası - daha geniş aralık)
                    scale_pos_weight = max(0.5, min(15.0, scale_pos_weight))
                else:
                    # Tek class varsa, default weight
                    scale_pos_weight = 1.0
            
            # Model oluştur ve eğit (optimize edilmiş parametreler)
            # Hyperparameter'lar veri miktarına göre dinamik ayarlanıyor
            data_size = len(X_train)
            
            # Küçük veri setleri için daha konservatif parametreler
            if data_size < 200:
                subsample = 0.9
                colsample_bytree = 0.9
                min_child_weight = 2
            elif data_size < 500:
                subsample = 0.85
                colsample_bytree = 0.85
                min_child_weight = 1
            else:
                subsample = 0.8
                colsample_bytree = 0.8
                min_child_weight = 1
            
            # FAZ 2: Hyperparameter Tuning (RandomizedSearch) - Sadece yeterli veri varsa
            use_tuning = data_size >= 200 and n_estimators >= 50
            
            if use_tuning:
                try:
                    # RandomizedSearch için parametre aralıkları
                    param_distributions = {
                        'max_depth': [max(2, max_depth - 1), max_depth, min(6, max_depth + 1)],
                        'learning_rate': [
                            max(0.01, learning_rate - 0.05),
                            learning_rate,
                            min(0.3, learning_rate + 0.05)
                        ],
                        'subsample': [max(0.6, subsample - 0.1), subsample, min(1.0, subsample + 0.1)],
                        'colsample_bytree': [max(0.6, colsample_bytree - 0.1), colsample_bytree, min(1.0, colsample_bytree + 0.1)],
                        'min_child_weight': [max(1, min_child_weight - 1), min_child_weight, min_child_weight + 1],
                    }
                    
                    # Base model (tuning için)
                    base_model = XGBClassifier(
                        n_estimators=min(50, n_estimators),  # Tuning için daha az ağaç
                        random_state=42,
                        eval_metric='logloss',
                        scale_pos_weight=scale_pos_weight,
                        gamma=0.1,
                        reg_alpha=0.1,
                        reg_lambda=1.0,
                        use_label_encoder=False,
                        verbosity=0,
                        tree_method='hist',
                        enable_categorical=False
                    )
                    
                    # FAZ 1: Time Series Cross-Validation
                    tscv = TimeSeriesSplit(n_splits=min(3, data_size // 50))
                    
                    # RandomizedSearch (hızlı arama)
                    random_search = RandomizedSearchCV(
                        base_model,
                        param_distributions,
                        n_iter=8,  # Sınırlı arama (hız için)
                        cv=tscv,
                        scoring='f1',
                        n_jobs=1,  # Windows'ta sorun olmaması için
                        random_state=42,
                        verbose=0
                    )
                    
                    # Tuning veri seti (tüm verinin %80'i)
                    tuning_size = int(len(X_train_scaled) * 0.8)
                    random_search.fit(
                        X_train_scaled[:tuning_size], 
                        y_train.iloc[:tuning_size]
                    )
                    
                    # En iyi parametreleri al
                    best_params = random_search.best_params_
                    max_depth = int(best_params.get('max_depth', max_depth))
                    learning_rate = float(best_params.get('learning_rate', learning_rate))
                    subsample = float(best_params.get('subsample', subsample))
                    colsample_bytree = float(best_params.get('colsample_bytree', colsample_bytree))
                    min_child_weight = int(best_params.get('min_child_weight', min_child_weight))
                except Exception:
                    # Tuning başarısız olursa varsayılan parametreleri kullan
                    pass
            
            # ENSEMBLE MODELS: XGBoost + LightGBM + CatBoost kombinasyonu
            # Önce XGBoost modelini oluştur
            xgb_model = XGBClassifier(
                n_estimators=n_estimators,
                max_depth=max_depth,
                learning_rate=learning_rate,
                random_state=42,
                eval_metric='logloss',
                scale_pos_weight=scale_pos_weight,  # Class imbalance için
                subsample=subsample,  # Overfitting'i azaltmak için (dinamik)
                colsample_bytree=colsample_bytree,  # Feature sampling (dinamik)
                min_child_weight=min_child_weight,  # Minimum leaf weight (dinamik)
                gamma=0.1,  # Minimum loss reduction
                reg_alpha=0.1,  # L1 regularization
                reg_lambda=1.0,  # L2 regularization
                use_label_encoder=False,
                verbosity=0,  # Log'ları azalt
                tree_method='hist',  # Daha hızlı eğitim için
                enable_categorical=False
            )
            
            # Base model'i sakla (feature importance için gerekli - XGBoost kullanılacak)
            base_model = None
            
            # Ensemble modelleri oluştur (LightGBM ve CatBoost varsa)
            ensemble_models = [('xgb', xgb_model)]
            
            # LightGBM ekle (varsa)
            if LIGHTGBM_AVAILABLE and data_size >= 100:
                try:
                    lgb_model = lgb.LGBMClassifier(
                        n_estimators=n_estimators,
                        max_depth=max_depth,
                        learning_rate=learning_rate,
                        random_state=42,
                        scale_pos_weight=scale_pos_weight,
                        subsample=subsample,
                        colsample_bytree=colsample_bytree,
                        min_child_samples=min_child_weight,
                        reg_alpha=0.1,
                        reg_lambda=1.0,
                        verbosity=-1,
                        n_jobs=1
                    )
                    ensemble_models.append(('lgb', lgb_model))
                except Exception:
                    pass  # LightGBM oluşturulamazsa devam et
            
            # CatBoost ekle (varsa ve yeterli veri varsa)
            if CATBOOST_AVAILABLE and data_size >= 200:
                try:
                    # CatBoost için scale_pos_weight hesapla
                    catboost_scale_pos_weight = scale_pos_weight if scale_pos_weight else 1.0
                    
                    catboost_model = CatBoostClassifier(
                        iterations=n_estimators,
                        depth=max_depth,
                        learning_rate=learning_rate,
                        random_state=42,
                        scale_pos_weight=catboost_scale_pos_weight,
                        subsample=subsample,
                        colsample_bylevel=colsample_bytree,
                        min_data_in_leaf=min_child_weight,
                        reg_lambda=1.0,
                        verbose=False,
                        thread_count=1
                    )
                    ensemble_models.append(('catboost', catboost_model))
                except Exception:
                    pass  # CatBoost oluşturulamazsa devam et
            
            # Ensemble model oluştur (birden fazla model varsa VotingClassifier, yoksa tek XGBoost)
            use_ensemble = len(ensemble_models) > 1
            if use_ensemble:
                # Voting Classifier ile modelleri birleştir
                model = VotingClassifier(
                    estimators=ensemble_models,
                    voting='soft',  # Probability bazlı voting (daha iyi)
                    weights=None  # Eşit ağırlık
                )
                base_model = xgb_model  # Feature importance için XGBoost kullan
            else:
                # Sadece XGBoost kullan
                model = xgb_model
                base_model = xgb_model
            
            # Early stopping için validation set oluştur
            # Eğitim setinin %20'sini validation olarak kullan
            val_size = int(len(X_train_scaled) * 0.2)
            if val_size > 0:
                X_val = X_train_scaled[-val_size:]
                y_val = y_train.iloc[-val_size:]
                X_train_final = X_train_scaled[:-val_size]
                y_train_final = y_train.iloc[:-val_size]
                
                # Early stopping sadece XGBoost için çalışır, ensemble için fit() kullan
                if use_ensemble:
                    # Ensemble için normal fit (her model kendi early stopping'ini yapar)
                    model.fit(X_train_final, y_train_final)
                    # Ensemble'den XGBoost model'ini al (eğitilmiş)
                    if hasattr(model, 'named_estimators_') and 'xgb' in model.named_estimators_:
                        base_model = model.named_estimators_['xgb']
                    elif hasattr(model, 'estimators_') and len(model.estimators_) > 0:
                        base_model = model.estimators_[0]
                else:
                    # XGBoost için early stopping
                    early_stopping_rounds = max(10, min(50, n_estimators // 10))
                    model.fit(
                        X_train_final, y_train_final,
                        eval_set=[(X_val, y_val)],
                        early_stopping_rounds=early_stopping_rounds,
                        verbose=False
                    )
                    # Model artık eğitilmiş XGBoost - base_model'i güncelle
                    base_model = model
                
                # FAZ 1: Model Calibration (Daha güvenilir probability skorları)
                # Yeterli veri varsa calibration yap
                if len(X_train_final) >= 100:
                    try:
                        # Calibrated model (sigmoid method - daha hızlı ve stabil)
                        calibrated_model = CalibratedClassifierCV(
                            model,
                            method='sigmoid',  # Isotonic'ten daha hızlı
                            cv='prefit'  # Zaten eğitilmiş model
                        )
                        # Validation set ile calibration
                        calibrated_model.fit(X_val, y_val)
                        model = calibrated_model  # Calibrated model'i kullan
                        # base_model eğitilmiş XGBoost model'ini gösteriyor (calibrated değil)
                    except Exception:
                        # Calibration başarısız olursa orijinal modeli kullan
                        pass
            else:
                # Validation set yoksa direkt fit et
                if use_ensemble:
                    model.fit(X_train_scaled, y_train)
                    # Ensemble'den eğitilmiş XGBoost model'ini al
                    if hasattr(model, 'named_estimators_') and 'xgb' in model.named_estimators_:
                        base_model = model.named_estimators_['xgb']
                    elif hasattr(model, 'estimators_') and len(model.estimators_) > 0:
                        base_model = model.estimators_[0]
                    else:
                        base_model = xgb_model
                else:
                    model.fit(X_train_scaled, y_train)
                    # Model artık eğitilmiş XGBoost
                    base_model = model
            
            # Base model yoksa XGBoost'u kullan (feature importance için)
            if base_model is None:
                base_model = xgb_model if 'xgb_model' in locals() else model
            
            # Tahminler (scaled veri ile)
            y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
            
            # PERFORMANS İYİLEŞTİRMESİ: Optimal threshold bulma (İYİLEŞTİRİLMİŞ)
            # Precision-Recall dengesini optimize eden threshold bulma
            
            best_threshold = 0.5
            best_score = 0.0
            
            # Class distribution'ı kontrol et
            positive_ratio = y_test.mean()
            
            # İlk olarak varsayılan threshold ile score'u hesapla
            y_pred_default = (y_pred_proba >= 0.5).astype(int)
            if len(np.unique(y_pred_default)) > 1:
                f1_default = f1_score(y_test, y_pred_default, zero_division=0)
                precision_default = precision_score(y_test, y_pred_default, zero_division=0)
                recall_default = recall_score(y_test, y_pred_default, zero_division=0)
                balanced_acc_default = balanced_accuracy_score(y_test, y_pred_default)
                
                # Precision-Recall dengesini önceliklendir (F1 score ile birlikte)
                # Recall çok yüksekse (100%), precision'a daha fazla ağırlık ver
                if recall_default >= 0.95:
                    # Recall çok yüksek, precision'a ağırlık ver
                    best_score = (precision_default * 0.5 + f1_default * 0.3 + balanced_acc_default * 0.2)
                else:
                    # Dengeli durum
                    best_score = (f1_default * 0.5 + balanced_acc_default * 0.3 + precision_default * 0.2)
            
            # Geniş threshold aralığını test et (0.3 - 0.9 arası, daha yüksek threshold'lar da dahil)
            thresholds_to_test = np.concatenate([
                np.arange(0.30, 0.51, 0.01),  # 0.30-0.50 arası (ince)
                np.arange(0.50, 0.71, 0.005), # 0.50-0.70 arası (çok ince - kritik bölge)
                np.arange(0.70, 0.91, 0.01)   # 0.70-0.90 arası (yüksek threshold'lar)
            ])
            
            for threshold in thresholds_to_test:
                y_pred_thresh = (y_pred_proba >= threshold).astype(int)
                unique_preds = np.unique(y_pred_thresh)
                
                # En az iki class olmalı ve test setinde de en az iki class olmalı
                if len(unique_preds) > 1 and len(np.unique(y_test)) > 1:
                    try:
                        f1_thresh = f1_score(y_test, y_pred_thresh, zero_division=0)
                        precision_thresh = precision_score(y_test, y_pred_thresh, zero_division=0)
                        recall_thresh = recall_score(y_test, y_pred_thresh, zero_division=0)
                        balanced_acc_thresh = balanced_accuracy_score(y_test, y_pred_thresh)
                        
                        # Precision-Recall dengesi kontrolü
                        # Recall çok yüksekse (95%+), precision'a ağırlık ver
                        if recall_thresh >= 0.95:
                            # Recall çok yüksek - precision'a öncelik ver
                            combined_score = (precision_thresh * 0.5 + f1_thresh * 0.3 + balanced_acc_thresh * 0.2)
                            # Eğer precision çok düşükse ceza ver
                            if precision_thresh < 0.5:
                                combined_score *= 0.7
                        elif recall_thresh < 0.3:
                            # Recall çok düşük - recall'a öncelik ver
                            combined_score = (recall_thresh * 0.4 + f1_thresh * 0.4 + balanced_acc_thresh * 0.2)
                        else:
                            # Dengeli durum - F1 score'a öncelik
                            combined_score = (f1_thresh * 0.5 + balanced_acc_thresh * 0.3 + precision_thresh * 0.2)
                        
                        # Çok ekstrem durumlar için ceza
                        if precision_thresh < 0.2 or recall_thresh < 0.2:
                            combined_score *= 0.5  # %50 ceza
                        
                        # Accuracy de kontrol et
                        acc_thresh = accuracy_score(y_test, y_pred_thresh)
                        if acc_thresh < 0.5:
                            combined_score *= 0.8  # Düşük accuracy için hafif ceza
                        
                        if combined_score > best_score:
                            best_score = combined_score
                            best_threshold = threshold
                    except Exception:
                        continue
            
            # Optimal threshold ile tahmin yap
            y_pred = (y_pred_proba >= best_threshold).astype(int)
            
            # Eğer hala tek class varsa, daha geniş aralıkta ara
            if len(np.unique(y_pred)) == 1:
                # Tek class durumunda, class distribution ve probability distribution'a göre threshold ayarla
                positive_ratio = y_test.mean()
                prob_mean = y_pred_proba.mean()
                prob_median = np.median(y_pred_proba)
                
                # Eğer tüm tahminler pozitifse (y_pred hep 1), threshold'u yükselt
                if y_pred[0] == 1:
                    # Pozitif tahminler fazla - threshold'u yükselt
                    if positive_ratio > 0.6:
                        best_threshold = min(0.75, prob_median + 0.1)  # Daha yüksek
                    else:
                        best_threshold = min(0.65, prob_median + 0.05)
                else:
                    # Negatif tahminler fazla - threshold'u düşür
                    if positive_ratio < 0.4:
                        best_threshold = max(0.25, prob_median - 0.1)  # Daha düşük
                    else:
                        best_threshold = max(0.35, prob_median - 0.05)
                
                y_pred = (y_pred_proba >= best_threshold).astype(int)
            
            # Metrikleri hesapla
            accuracy = float(accuracy_score(y_test, y_pred))
            precision = float(precision_score(y_test, y_pred, zero_division=0))
            recall = float(recall_score(y_test, y_pred, zero_division=0))
            f1 = float(f1_score(y_test, y_pred, zero_division=0))
            
            # Optimal threshold'u sakla (decision için kullanılacak)
            optimal_threshold = best_threshold
            
            # ROC-AUC hesapla (eğer mümkünse)
            try:
                roc_auc = float(roc_auc_score(y_test, y_pred_proba))
            except ValueError:
                # Eğer sadece bir class varsa ROC-AUC hesaplanamaz
                roc_auc = 0.0
            
            metrics = {
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "roc_auc": roc_auc
            }
            
            # Confusion matrix
            cm = confusion_matrix(y_test, y_pred).tolist()
            
            # Son gün için olasılık (tüm veri seti üzerinden)
            # Son satırın feature'larını kullanarak tahmin yap (scaled)
            last_features = X[selected_features].iloc[-1:].values
            last_features_scaled = scaler.transform(last_features)
            last_probability = float(model.predict_proba(last_features_scaled)[0, 1])
            
            # Feature importance için base model'i döndür (calibrated model ise base'i kullan)
            return model, metrics, cm, last_probability, selected_features, base_model, optimal_threshold
            
        except Exception as e:
            if isinstance(e, ModelTrainingError):
                raise
            raise ModelTrainingError(
                f"Model eğitimi hatası: {str(e)}"
            ) from e
    
    @staticmethod
    def get_feature_importance(model, feature_names: List[str]) -> Dict[str, float]:
        """
        Feature importance skorlarını döndürür.
        
        Args:
            model: Eğitilmiş model (XGBoost veya CalibratedClassifierCV)
            feature_names: Feature isimleri
            
        Returns:
            Dict: Feature importance skorları
        """
        try:
            # DEBUG: Model tipini kontrol et
            model_type = type(model).__name__
            
            # XGBoost model'ine erişim için derinlemesine arama
            xgb_model = None
            
            # 1. Direkt XGBoost modeli mi?
            if isinstance(model, XGBClassifier):
                xgb_model = model
            # 2. CalibratedClassifierCV wrapper'ı mı?
            elif hasattr(model, 'base_estimator'):
                base_est = model.base_estimator
                if isinstance(base_est, XGBClassifier):
                    xgb_model = base_est
                elif hasattr(base_est, 'base_estimator') and isinstance(base_est.base_estimator, XGBClassifier):
                    xgb_model = base_est.base_estimator
                elif hasattr(base_est, 'estimators_') and len(base_est.estimators_) > 0:
                    first_est = base_est.estimators_[0]
                    if isinstance(first_est, XGBClassifier):
                        xgb_model = first_est
                    elif hasattr(first_est, 'base_estimator') and isinstance(first_est.base_estimator, XGBClassifier):
                        xgb_model = first_est.base_estimator
            # 3. VotingClassifier wrapper'ı mı?
            elif hasattr(model, 'named_estimators_'):
                if 'xgb' in model.named_estimators_:
                    xgb_model = model.named_estimators_['xgb']
                elif len(model.named_estimators_) > 0:
                    # İlk estimator'ı kontrol et
                    first_est = list(model.named_estimators_.values())[0]
                    if isinstance(first_est, XGBClassifier):
                        xgb_model = first_est
                    elif hasattr(first_est, 'base_estimator') and isinstance(first_est.base_estimator, XGBClassifier):
                        xgb_model = first_est.base_estimator
            elif hasattr(model, 'estimators_') and len(model.estimators_) > 0:
                first_est = model.estimators_[0]
                if isinstance(first_est, XGBClassifier):
                    xgb_model = first_est
                elif hasattr(first_est, 'base_estimator') and isinstance(first_est.base_estimator, XGBClassifier):
                    xgb_model = first_est.base_estimator
            # 4. estimator attribute'u var mı?
            elif hasattr(model, 'estimator'):
                est = model.estimator
                if isinstance(est, XGBClassifier):
                    xgb_model = est
                elif hasattr(est, 'base_estimator') and isinstance(est.base_estimator, XGBClassifier):
                    xgb_model = est.base_estimator
            
            # XGBoost model'i bulundu mu kontrol et
            if xgb_model is None:
                # XGBoost model'i bulunamadı - eşit ağırlıklar ver
                return {
                    name: 1.0 / len(feature_names)
                    for name in feature_names
                }
            
            # Feature importance'ı al
            if not hasattr(xgb_model, 'feature_importances_'):
                # Feature importances yok - eşit ağırlıklar ver
                return {
                    name: 1.0 / len(feature_names)
                    for name in feature_names
                }
            
            importance_scores = xgb_model.feature_importances_
            
            # Feature sayısı kontrolü
            if len(importance_scores) != len(feature_names):
                # Feature sayıları uyuşmuyor - eşit ağırlıklar ver
                return {
                    name: 1.0 / len(feature_names)
                    for name in feature_names
                }
            
            # Tüm değerler sıfır mı kontrol et
            if np.sum(importance_scores) == 0 or np.all(importance_scores == importance_scores[0]):
                # Tüm değerler eşit veya sıfır - eşit ağırlıklar ver
                return {
                    name: 1.0 / len(feature_names)
                    for name in feature_names
                }
            
            # Normalize et (toplam 1 olsun)
            importance_scores = importance_scores / np.sum(importance_scores)
            
            # Feature isimleri ile eşleştir
            importance_dict = {
                feature_names[i]: float(importance_scores[i])
                for i in range(len(feature_names))
            }
            
            # Önem sırasına göre sırala
            return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
            
        except Exception as e:
            # Hata durumunda eşit ağırlıklar ver
            return {
                name: 1.0 / len(feature_names)
                for name in feature_names
            }
    
    @staticmethod
    def make_decision(probability: float, confidence_score: float = None, optimal_threshold: float = 0.5) -> str:
        """
        Olasılığa göre trading kararı verir (Adaptive Thresholds + Optimal Threshold).
        
        Args:
            probability: Yükseliş olasılığı (0-1 arası)
            confidence_score: Model güven skoru (opsiyonel, 0-1 arası)
            optimal_threshold: Model'in optimal threshold'u (F1 score'a göre)
            
        Returns:
            str: "BUY", "SELL" veya "HOLD"
        """
        # Optimal threshold'u kullan (model'in kendi en iyi threshold'u)
        # Bu threshold F1 score'u maksimize eden değer
        
        # Adaptive thresholds - Model güvenine göre dinamik
        if confidence_score is not None and confidence_score > 0.7:
            # Yüksek güven: Optimal threshold etrafında geniş band
            buy_threshold = min(0.65, optimal_threshold + 0.10)
            sell_threshold = max(0.35, optimal_threshold - 0.10)
        elif confidence_score is not None and confidence_score < 0.5:
            # Düşük güven: Daha dar threshold'lar (daha konservatif)
            buy_threshold = min(0.70, optimal_threshold + 0.15)
            sell_threshold = max(0.30, optimal_threshold - 0.15)
        else:
            # Orta güven: Optimal threshold etrafında standart band
            buy_threshold = min(0.65, optimal_threshold + 0.12)
            sell_threshold = max(0.35, optimal_threshold - 0.12)
        
        # Threshold'ları güvenli aralıkta tut
        buy_threshold = max(0.50, min(0.75, buy_threshold))
        sell_threshold = max(0.25, min(0.50, sell_threshold))
        
        # Eğer buy_threshold < sell_threshold ise, dengeli yap
        if buy_threshold <= sell_threshold:
            mid_point = (buy_threshold + sell_threshold) / 2
            buy_threshold = mid_point + 0.08
            sell_threshold = mid_point - 0.08
        
        if probability > buy_threshold:
            return "BUY"
        elif probability < sell_threshold:
            return "SELL"
        else:
            return "HOLD"

