import { apiClient } from '../client';
import type { AiresponseResponse } from '../types/airesponse.types';

export const aiResponse = {
  get: (id: number) =>
    apiClient.get<AiresponseResponse>('/api/v1/ai/response', {
      params: {
        id,
      },
    }),
};
