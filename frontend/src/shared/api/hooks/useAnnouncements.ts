import { useState } from 'react';
import type {
  ActionRequest,
  AnnouncementsResponce,
} from '../types/announcements.types';
import { announcements } from '../endpoints/announcements';

export const useAnnouncements = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [statusCode, setStatusCode] = useState<number | null>(null);
  const [announcementsResp, setAnnouncementsResp] =
    useState<AnnouncementsResponce>();

  const getAnnouncements = async (page: number) => {
    try {
      setIsLoading(true);

      const resp = await announcements.get(page).catch((error) => {
        if (error.response) {
          // Сервер ответил с кодом 4xx/5xx
          setStatusCode(error.response.status);
          throw new Error(error.response.statusText);
        } else if (error.request) {
          // Запрос был сделан, но нет ответа (сетевая ошибка)
          setStatusCode(0);
          throw new Error('Network error');
        } else {
          // Что-то пошло не так при настройке запроса
          throw new Error(error.message);
        }
      });

      if (resp.status !== 200) throw new Error(resp.statusText);
      setAnnouncementsResp(resp.data);
    } catch (error) {
      setIsLoading(false);
      setError(error as string);
    } finally {
      setIsLoading(false);
    }
  };

  const action = async (body: ActionRequest) => {
    try {
      setIsLoading(true);

      await announcements.action(body);
    } catch (error) {
      setIsLoading(false);
      setError(error as string);
    } finally {
      setIsLoading(false);
    }
  };

  return {
    getAnnouncements,
    action,
    isLoading,
    error,
    announcementsResp,
    statusCode,
  };
};
