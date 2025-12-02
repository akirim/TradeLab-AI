import { Card } from '@/components/common/Card';
import { formatPercentage } from '@/utils/formatters';
import { DECISION_COLORS } from '@/utils/constants';
import {
  ArrowUpIcon,
  ArrowDownIcon,
  MinusIcon,
} from '@heroicons/react/24/solid';

export interface DecisionCardProps {
  decision: 'BUY' | 'SELL' | 'HOLD';
  probability: number;
  confidence?: number;
}

export const DecisionCard = ({
  decision,
  probability,
  confidence,
}: DecisionCardProps) => {
  const colors = DECISION_COLORS[decision];
  const isDark = document.documentElement.classList.contains('dark');
  const colorScheme = isDark ? colors : colors.light;

  const icons = {
    BUY: ArrowUpIcon,
    SELL: ArrowDownIcon,
    HOLD: MinusIcon,
  };

  const labels = {
    BUY: 'AL',
    SELL: 'SAT',
    HOLD: 'BEKLE',
  };

  const descriptions = {
    BUY: 'Yükseliş beklentisi',
    SELL: 'Düşüş beklentisi',
    HOLD: 'Beklemede kal',
  };

  const Icon = icons[decision];

  return (
    <Card className={`${colorScheme.border} border-2`}>
      <div className="flex flex-col items-center text-center">
        <div
          className={`${colorScheme.bg} ${colorScheme.text} rounded-full p-4 mb-4`}
        >
          <Icon className="h-12 w-12" />
        </div>

        <h2 className="text-3xl font-bold mb-2">{labels[decision]}</h2>
        <p className="text-slate-600 dark:text-slate-400 mb-4">
          {descriptions[decision]}
        </p>

        <div className="w-full space-y-2">
          <div>
            <p className="text-sm text-slate-600 dark:text-slate-400 mb-1">
              Yükseliş Olasılığı
            </p>
            <p className="text-2xl font-bold">{formatPercentage(probability)}</p>
          </div>

          {confidence !== undefined && (
            <div className="pt-2 border-t border-slate-200 dark:border-slate-700">
              <p className="text-sm text-slate-600 dark:text-slate-400 mb-1">
                Güven Skoru (ROC-AUC)
              </p>
              <p className="text-lg font-semibold">
                {formatPercentage(confidence)}
              </p>
            </div>
          )}
        </div>
      </div>
    </Card>
  );
};

