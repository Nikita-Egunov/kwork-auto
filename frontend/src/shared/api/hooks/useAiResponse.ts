import { AxiosError } from 'axios';
import { useState } from 'react';
import { aiResponse } from '../endpoints/airesponse';
import type { AiresponseResponse } from '../types/airesponse.types';

export const useAiResponse = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [aiResponseData, setAiResponseData] =
    useState<AiresponseResponse | null>(null);

  const getAiResponse = async (id: number) => {
    try {
      setIsLoading(true);
      setError(null);

      const resp = await aiResponse.get(id);

      setAiResponseData(resp.data);
    } catch (error: unknown) {
      if (error instanceof AxiosError) {
        setError(error.message);
      } else if (error instanceof Error) {
        setError(error.message);
      } else {
        setError('An unknown error occurred');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return {
    isLoading,
    error,
    getAiResponse,
    aiResponseData,
  };
};
