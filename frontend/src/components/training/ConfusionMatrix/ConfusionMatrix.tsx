import { Card } from '@/components/common/Card';
import { formatPercentage } from '@/utils/formatters';

export interface ConfusionMatrixProps {
  matrix: number[][];
}

export const ConfusionMatrix = ({ matrix }: ConfusionMatrixProps) => {
  // Calculate totals
  const total = matrix.reduce(
    (sum, row) => sum + row.reduce((rowSum, cell) => rowSum + cell, 0),
    0
  );

  const trueNegatives = matrix[0][0];
  const falsePositives = matrix[0][1];
  const falseNegatives = matrix[1][0];
  const truePositives = matrix[1][1];

  const getCellIntensity = (value: number) => {
    const percentage = total > 0 ? value / total : 0;
    return Math.min(percentage * 3, 1);
  };

  const getCellColorClass = (value: number, rowIndex: number, colIndex: number) => {
    const intensity = getCellIntensity(value);
    
    if (rowIndex === colIndex) {
      // Diagonal (correct predictions) - Green
      if (intensity > 0.7) return 'bg-green-600 dark:bg-green-700';
      if (intensity > 0.4) return 'bg-green-500 dark:bg-green-600';
      return 'bg-green-400 dark:bg-green-500';
    } else {
      // Off-diagonal (incorrect predictions) - Red
      if (intensity > 0.7) return 'bg-red-600 dark:bg-red-700';
      if (intensity > 0.4) return 'bg-red-500 dark:bg-red-600';
      return 'bg-red-400 dark:bg-red-500';
    }
  };

  const getTextColor = (value: number) => {
    const percentage = total > 0 ? value / total : 0;
    return percentage > 0.3 ? 'text-white' : 'text-slate-900 dark:text-slate-100';
  };

  return (
    <Card title="Karışıklık Matrisi" subtitle="Model tahminlerinin gerçek değerlerle karşılaştırması">
      <div className="overflow-x-auto">
        <div className="inline-block min-w-full">
          <table className="min-w-full">
            <thead>
              <tr>
                <th className="px-4 py-2 text-left text-sm font-medium text-slate-700 dark:text-slate-300">
                  Gerçek / Tahmin
                </th>
                <th className="px-4 py-2 text-center text-sm font-medium text-slate-700 dark:text-slate-300">
                  Negatif
                </th>
                <th className="px-4 py-2 text-center text-sm font-medium text-slate-700 dark:text-slate-300">
                  Pozitif
                </th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-4 py-2 text-sm font-medium text-slate-700 dark:text-slate-300">
                  Negatif
                </td>
                <td
                  className={`px-4 py-3 text-center font-semibold ${
                    getCellColorClass(trueNegatives, 0, 0)
                  } ${getTextColor(trueNegatives)}`}
                >
                  <div>{trueNegatives}</div>
                  <div className="text-xs opacity-80">
                    {formatPercentage(total > 0 ? trueNegatives / total : 0)}
                  </div>
                </td>
                <td
                  className={`px-4 py-3 text-center font-semibold ${
                    getCellColorClass(falsePositives, 0, 1)
                  } ${getTextColor(falsePositives)}`}
                >
                  <div>{falsePositives}</div>
                  <div className="text-xs opacity-80">
                    {formatPercentage(total > 0 ? falsePositives / total : 0)}
                  </div>
                </td>
              </tr>
              <tr>
                <td className="px-4 py-2 text-sm font-medium text-slate-700 dark:text-slate-300">
                  Pozitif
                </td>
                <td
                  className={`px-4 py-3 text-center font-semibold ${
                    getCellColorClass(falseNegatives, 1, 0)
                  } ${getTextColor(falseNegatives)}`}
                >
                  <div>{falseNegatives}</div>
                  <div className="text-xs opacity-80">
                    {formatPercentage(total > 0 ? falseNegatives / total : 0)}
                  </div>
                </td>
                <td
                  className={`px-4 py-3 text-center font-semibold ${
                    getCellColorClass(truePositives, 1, 1)
                  } ${getTextColor(truePositives)}`}
                >
                  <div>{truePositives}</div>
                  <div className="text-xs opacity-80">
                    {formatPercentage(total > 0 ? truePositives / total : 0)}
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
        <div className="p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
          <p className="font-semibold text-green-800 dark:text-green-300">
            Doğru Tahminler
          </p>
          <p className="text-green-600 dark:text-green-400">
            {trueNegatives + truePositives} / {total} ({formatPercentage((trueNegatives + truePositives) / total)})
          </p>
        </div>
        <div className="p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
          <p className="font-semibold text-red-800 dark:text-red-300">
            Yanlış Tahminler
          </p>
          <p className="text-red-600 dark:text-red-400">
            {falsePositives + falseNegatives} / {total} ({formatPercentage((falsePositives + falseNegatives) / total)})
          </p>
        </div>
      </div>
    </Card>
  );
};

