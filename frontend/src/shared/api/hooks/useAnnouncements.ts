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

      const resp = await announcements.get(page).catch((resp) => {
        setStatusCode(resp.status);

        throw new Error(resp.statusText);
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
