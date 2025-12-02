import { useState } from 'react';
import { useTrainModel } from '@/hooks/useApi';
import { TrainingForm } from '@/components/training/TrainingForm';
import { DecisionCard } from '@/components/training/DecisionCard';
import { MetricsCard } from '@/components/training/MetricsCard';
import { ConfusionMatrix } from '@/components/training/ConfusionMatrix';
import { FeatureImportance } from '@/components/training/FeatureImportance';
import { StockChart } from '@/components/training/StockChart';
import { ErrorMessage } from '@/components/common/ErrorMessage';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { TrainFormData } from '@/utils/validators';

const TrainingPage = () => {
  const [trainRequest, setTrainRequest] = useState<TrainFormData | null>(null);
  const { mutate, data, error, isPending } = useTrainModel();

  const handleSubmit = (formData: TrainFormData) => {
    setTrainRequest(formData);
    mutate(formData, {
      onError: () => {
        // Error is handled by the error message component
      },
    });
  };

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="text-center">
        <h1 className="text-4xl font-bold text-slate-900 dark:text-slate-100 mb-4">
          TradeLab AI
        </h1>
        <p className="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
          Makine öğrenmesi ile borsa tahminleri yapın. XGBoost, LightGBM ve CatBoost
          ensemble modelleri kullanarak akıllı trading kararları alın.
        </p>
      </div>

      {/* Form and Results Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column - Form */}
        <div>
          <TrainingForm onSubmit={handleSubmit} isLoading={isPending} />
        </div>

        {/* Right Column - Results */}
        <div className="space-y-6">
          {isPending && (
            <div className="card flex flex-col items-center justify-center py-12">
              <LoadingSpinner size="lg" />
              <p className="mt-4 text-slate-600 dark:text-slate-400">
                Model eğitiliyor... Bu işlem birkaç dakika sürebilir.
              </p>
            </div>
          )}

          {error && (
            <ErrorMessage
              message={error.message || 'Model eğitimi sırasında bir hata oluştu.'}
            />
          )}

          {data && !isPending && (
            <>
              <DecisionCard
                decision={data.decision}
                probability={data.probability}
                confidence={data.metrics.roc_auc}
              />
            </>
          )}
        </div>
      </div>

      {/* Results Section - Full Width */}
      {data && !isPending && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <MetricsCard metrics={data.metrics} />
            <ConfusionMatrix matrix={data.confusion_matrix} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <FeatureImportance features={data.feature_importance} />
            <StockChart data={data.graph_data} symbol={trainRequest?.symbol} />
          </div>
        </div>
      )}
    </div>
  );
};

export default TrainingPage;

