import { Card } from '@/components/common/Card';
import { formatPercentage } from '@/utils/formatters';

export interface FeatureImportanceProps {
  features: Record<string, number>;
  limit?: number;
}

export const FeatureImportance = ({
  features,
  limit = 10,
}: FeatureImportanceProps) => {
  // Sort features by importance and take top N
  const sortedFeatures = Object.entries(features)
    .sort(([, a], [, b]) => b - a)
    .slice(0, limit);

  const maxImportance = sortedFeatures[0]?.[1] || 1;
  const minImportance = sortedFeatures[sortedFeatures.length - 1]?.[1] || 0;
  
  // Check if all values are equal (within small tolerance)
  const allEqual = sortedFeatures.every(([, val]) => 
    Math.abs(val - maxImportance) < 0.0001
  );
  
  // If all values are equal, use a different normalization
  // Show relative differences even when values are close
  const importanceRange = maxImportance - minImportance || 1;

  return (
    <Card
      title="Özellik Önemi"
      subtitle={`En önemli ${limit} özellik${allEqual ? ' (Değerler eşit - model tüm özelliklere eşit ağırlık veriyor)' : ''}`}
    >
      {allEqual && (
        <div className="mb-4 p-3 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-lg">
          <p className="text-sm text-amber-800 dark:text-amber-400">
            ⚠️ Tüm özellikler eşit öneme sahip. Bu durum, model'den feature importance'ın düzgün çıkarılamadığını gösterebilir.
          </p>
        </div>
      )}
      <div className="space-y-3">
        {sortedFeatures.map(([feature, importance], index) => {
          // Enhanced normalization to show differences even when values are close
          let percentage: number;
          if (allEqual) {
            // If all equal, still show bars but with visual distinction
            percentage = 100 - (index * 5); // Slight gradient
          } else {
            // Normal normalization with min-max scaling for better visualization
            percentage = importanceRange > 0 
              ? ((importance - minImportance) / importanceRange) * 100
              : 100;
          }

          return (
            <div key={feature} className="space-y-1">
              <div className="flex items-center justify-between text-sm">
                <span className="font-medium text-slate-700 dark:text-slate-300">
                  {feature}
                </span>
                <span className="text-slate-600 dark:text-slate-400">
                  {importance.toFixed(4)}
                  {!allEqual && index === 0 && (
                    <span className="ml-2 text-xs text-green-600 dark:text-green-400">
                      (En yüksek)
                    </span>
                  )}
                </span>
              </div>
              <div className="w-full bg-slate-200 dark:bg-slate-700 rounded-full h-2 overflow-hidden">
                <div
                  className={`h-full transition-all duration-500 ${
                    index < 3
                      ? 'bg-blue-600 dark:bg-blue-500'
                      : index < 6
                      ? 'bg-blue-500 dark:bg-blue-400'
                      : 'bg-blue-400 dark:bg-blue-300'
                  }`}
                  style={{ width: `${Math.max(percentage, 5)}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </Card>
  );
};

