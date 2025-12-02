import { useMutation, useQuery } from '@tanstack/react-query';
import { trainModel, healthCheck } from '@/api/endpoints';
import { TrainRequest, TrainResponse } from '@/api/models';

/**
 * Hook for training model
 */
export const useTrainModel = () => {
  return useMutation<TrainResponse, Error, TrainRequest>({
    mutationFn: trainModel,
    retry: 1,
  });
};

/**
 * Hook for health check
 */
export const useHealthCheck = (enabled: boolean = false) => {
  return useQuery({
    queryKey: ['health'],
    queryFn: healthCheck,
    enabled,
    retry: 1,
    refetchOnWindowFocus: false,
  });
};

