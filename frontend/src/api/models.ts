/**
 * API request and response types
 */

export interface TrainRequest {
  symbol: string;
  period: '1y' | '2y' | '5y' | 'max';
  n_estimators: number;
  max_depth: number;
  learning_rate: number;
  test_size: number;
}

export interface MetricsResponse {
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  roc_auc: number;
}

export interface GraphDataPoint {
  date: string;
  close: number;
}

export interface TrainResponse {
  metrics: MetricsResponse;
  confusion_matrix: number[][];
  feature_importance: Record<string, number>;
  probability: number;
  decision: 'BUY' | 'SELL' | 'HOLD';
  graph_data: GraphDataPoint[];
}

export interface ApiError {
  detail: string;
}

