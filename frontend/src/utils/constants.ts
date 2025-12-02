/**
 * API base URL
 */
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * API timeout in milliseconds
 */
export const API_TIMEOUT = 30000; // 30 seconds

/**
 * Popular stock symbols for autocomplete
 */
export const POPULAR_SYMBOLS = [
  'AAPL',
  'MSFT',
  'GOOGL',
  'AMZN',
  'TSLA',
  'META',
  'NVDA',
  'THYAO.IS',
  'AKBNK.IS',
  'GARAN.IS',
  'XU100.IS',
  'BIMAS.IS',
  'PETKM.IS',
  'KOZAL.IS',
];

/**
 * Period options
 */
export const PERIOD_OPTIONS = [
  { value: '1y', label: '1 Yıl' },
  { value: '2y', label: '2 Yıl' },
  { value: '5y', label: '5 Yıl' },
  { value: 'max', label: 'Maksimum' },
] as const;

/**
 * Model parameter ranges
 */
export const MODEL_PARAMS = {
  n_estimators: { min: 10, max: 500, default: 100, step: 10 },
  max_depth: { min: 1, max: 10, default: 3, step: 1 },
  learning_rate: { min: 0.01, max: 0.5, default: 0.1, step: 0.01 },
  test_size: { min: 0.1, max: 0.4, default: 0.2, step: 0.05 },
} as const;

/**
 * Decision colors
 */
export const DECISION_COLORS = {
  BUY: {
    bg: 'bg-green-500',
    text: 'text-green-50',
    border: 'border-green-600',
    light: {
      bg: 'bg-green-600',
      text: 'text-white',
      border: 'border-green-700',
    },
  },
  SELL: {
    bg: 'bg-red-500',
    text: 'text-red-50',
    border: 'border-red-600',
    light: {
      bg: 'bg-red-600',
      text: 'text-white',
      border: 'border-red-700',
    },
  },
  HOLD: {
    bg: 'bg-amber-500',
    text: 'text-amber-50',
    border: 'border-amber-600',
    light: {
      bg: 'bg-amber-600',
      text: 'text-white',
      border: 'border-amber-700',
    },
  },
} as const;

