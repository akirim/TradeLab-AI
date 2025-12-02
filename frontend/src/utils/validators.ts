import { z } from 'zod';

/**
 * Training form validation schema
 */
export const trainFormSchema = z.object({
  symbol: z
    .string()
    .min(1, 'Sembol boş olamaz')
    .transform((val) => val.trim().toUpperCase()),
  period: z.enum(['1y', '2y', '5y', 'max'], {
    required_error: 'Veri aralığı seçiniz',
  }),
  n_estimators: z
    .number()
    .min(10, 'En az 10 olmalıdır')
    .max(500, 'En fazla 500 olmalıdır'),
  max_depth: z
    .number()
    .min(1, 'En az 1 olmalıdır')
    .max(10, 'En fazla 10 olmalıdır'),
  learning_rate: z
    .number()
    .min(0.01, 'En az 0.01 olmalıdır')
    .max(0.5, 'En fazla 0.5 olmalıdır'),
  test_size: z
    .number()
    .min(0.1, 'En az 0.1 olmalıdır')
    .max(0.4, 'En fazla 0.4 olmalıdır'),
});

export type TrainFormData = z.infer<typeof trainFormSchema>;

