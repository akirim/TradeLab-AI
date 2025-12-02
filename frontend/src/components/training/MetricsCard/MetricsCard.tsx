import { Card } from '@/components/common/Card';
import { MetricsResponse } from '@/api/models';
import { formatPercentage } from '@/utils/formatters';

export interface MetricsCardProps {
  metrics: MetricsResponse;
}

interface MetricItem {
  label: string;
  value: number;
  description: string;
}

export const MetricsCard = ({ metrics }: MetricsCardProps) => {
  const metricItems: MetricItem[] = [
    {
      label: 'Doğruluk',
      value: metrics.accuracy,
      description: 'Genel doğru tahmin oranı',
    },
    {
      label: 'Kesinlik',
      value: metrics.precision,
      description: 'Pozitif tahminlerin doğruluğu',
    },
    {
      label: 'Duyarlılık',
      value: metrics.recall,
      description: 'Gerçek pozitifleri yakalama oranı',
    },
    {
      label: 'F1 Skoru',
      value: metrics.f1,
      description: 'Kesinlik ve duyarlılığın harmonik ortalaması',
    },
    {
      label: 'ROC-AUC',
      value: metrics.roc_auc,
      description: 'Model ayrım gücü',
    },
  ];

  const getColorClass = (value: number) => {
    if (value >= 0.7) return 'text-green-600 dark:text-green-400';
    if (value >= 0.6) return 'text-blue-600 dark:text-blue-400';
    if (value >= 0.5) return 'text-amber-600 dark:text-amber-400';
    return 'text-red-600 dark:text-red-400';
  };

  return (
    <Card title="Performans Metrikleri">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {metricItems.map((item) => (
          <div
            key={item.label}
            className="p-4 bg-slate-50 dark:bg-slate-900 rounded-lg border border-slate-200 dark:border-slate-700"
          >
            <p className="text-sm text-slate-600 dark:text-slate-400 mb-1">
              {item.label}
            </p>
            <p className={`text-2xl font-bold mb-1 ${getColorClass(item.value)}`}>
              {formatPercentage(item.value)}
            </p>
            <p className="text-xs text-slate-500 dark:text-slate-500">
              {item.description}
            </p>
          </div>
        ))}
      </div>
    </Card>
  );
};

