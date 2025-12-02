import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { trainFormSchema, TrainFormData } from '@/utils/validators';
import { Input } from '@/components/common/Input';
import { Select } from '@/components/common/Select';
import { Button } from '@/components/common/Button';
import { Card } from '@/components/common/Card';
import { PERIOD_OPTIONS, MODEL_PARAMS, POPULAR_SYMBOLS } from '@/utils/constants';
import { useState } from 'react';

export interface TrainingFormProps {
  onSubmit: (data: TrainFormData) => void;
  isLoading?: boolean;
}

export const TrainingForm = ({ onSubmit, isLoading = false }: TrainingFormProps) => {
  const [showAdvanced, setShowAdvanced] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch,
  } = useForm<TrainFormData>({
    resolver: zodResolver(trainFormSchema),
    defaultValues: {
      symbol: '',
      period: '2y',
      n_estimators: MODEL_PARAMS.n_estimators.default,
      max_depth: MODEL_PARAMS.max_depth.default,
      learning_rate: MODEL_PARAMS.learning_rate.default,
      test_size: MODEL_PARAMS.test_size.default,
    },
  });

  const nEstimators = watch('n_estimators');
  const maxDepth = watch('max_depth');
  const learningRate = watch('learning_rate');
  const testSize = watch('test_size');

  return (
    <Card title="Model Eğitimi" subtitle="Hisse senedi sembolü ve model parametrelerini girin">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Symbol Input */}
        <div>
          <Input
            label="Hisse Senedi Sembolü"
            placeholder="örn: AAPL, THYAO.IS"
            error={errors.symbol?.message}
            helperText="Yahoo Finance sembolü girin (örn: AAPL, THYAO.IS)"
            {...register('symbol')}
          />
          
          {/* Popular symbols suggestions */}
          <div className="mt-2">
            <p className="text-xs text-slate-600 dark:text-slate-400 mb-2">Popüler semboller:</p>
            <div className="flex flex-wrap gap-2">
              {POPULAR_SYMBOLS.slice(0, 8).map((symbol) => (
                <button
                  key={symbol}
                  type="button"
                  onClick={() => setValue('symbol', symbol)}
                  className="px-2 py-1 text-xs bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 rounded hover:bg-slate-200 dark:hover:bg-slate-600 transition-colors"
                >
                  {symbol}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Period Select */}
        <Select
          label="Veri Aralığı"
          options={PERIOD_OPTIONS}
          error={errors.period?.message}
          {...register('period')}
        />

        {/* Advanced Parameters Toggle */}
        <div>
          <button
            type="button"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="text-sm text-blue-600 dark:text-blue-400 hover:underline"
          >
            {showAdvanced ? '▼' : '▶'} Gelişmiş Parametreler
          </button>
        </div>

        {showAdvanced && (
          <div className="space-y-4 pt-4 border-t border-slate-200 dark:border-slate-700">
            {/* N Estimators */}
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                Ağaç Sayısı (N Estimators): {nEstimators}
              </label>
              <input
                type="range"
                min={MODEL_PARAMS.n_estimators.min}
                max={MODEL_PARAMS.n_estimators.max}
                step={MODEL_PARAMS.n_estimators.step}
                {...register('n_estimators', { valueAsNumber: true })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400 mt-1">
                <span>{MODEL_PARAMS.n_estimators.min}</span>
                <span>{MODEL_PARAMS.n_estimators.max}</span>
              </div>
            </div>

            {/* Max Depth */}
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                Maksimum Derinlik: {maxDepth}
              </label>
              <input
                type="range"
                min={MODEL_PARAMS.max_depth.min}
                max={MODEL_PARAMS.max_depth.max}
                step={MODEL_PARAMS.max_depth.step}
                {...register('max_depth', { valueAsNumber: true })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400 mt-1">
                <span>{MODEL_PARAMS.max_depth.min}</span>
                <span>{MODEL_PARAMS.max_depth.max}</span>
              </div>
            </div>

            {/* Learning Rate */}
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                Öğrenme Hızı: {learningRate.toFixed(2)}
              </label>
              <input
                type="range"
                min={MODEL_PARAMS.learning_rate.min}
                max={MODEL_PARAMS.learning_rate.max}
                step={MODEL_PARAMS.learning_rate.step}
                {...register('learning_rate', { valueAsNumber: true })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400 mt-1">
                <span>{MODEL_PARAMS.learning_rate.min.toFixed(2)}</span>
                <span>{MODEL_PARAMS.learning_rate.max.toFixed(2)}</span>
              </div>
            </div>

            {/* Test Size */}
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                Test Veri Seti Oranı: {(testSize * 100).toFixed(0)}%
              </label>
              <input
                type="range"
                min={MODEL_PARAMS.test_size.min}
                max={MODEL_PARAMS.test_size.max}
                step={MODEL_PARAMS.test_size.step}
                {...register('test_size', { valueAsNumber: true })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-slate-500 dark:text-slate-400 mt-1">
                <span>{(MODEL_PARAMS.test_size.min * 100).toFixed(0)}%</span>
                <span>{(MODEL_PARAMS.test_size.max * 100).toFixed(0)}%</span>
              </div>
            </div>
          </div>
        )}

        {/* Submit Button */}
        <Button type="submit" fullWidth isLoading={isLoading} size="lg">
          Model Eğitimi Başlat
        </Button>
      </form>
    </Card>
  );
};

