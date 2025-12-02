import apiClient from './client';
import { TrainRequest, TrainResponse } from './models';

/**
 * Train model endpoint
 */
export const trainModel = async (request: TrainRequest): Promise<TrainResponse> => {
  const response = await apiClient.post<TrainResponse>('/train', request);
  return response.data;
};

/**
 * Health check endpoint
 */
export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await apiClient.get<{ status: string }>('/health');
  return response.data;
};

