import { apiClient } from '../client';
import type {
  ActionRequest,
  ActionResponce,
  AnnouncementsResponce,
} from '../types/announcements.types';

export const announcements = {
  get: async (page: number) =>
    await apiClient.get<AnnouncementsResponce>(
      `/api/v1/announcements/${page}`,
      { timeout: 0 }
    ),
  action: async (body: ActionRequest) =>
    await apiClient.post<ActionResponce>('/api/v1/announcements/action', {
      body,
    }),
};
