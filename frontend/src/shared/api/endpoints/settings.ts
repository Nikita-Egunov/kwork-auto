import { apiClient } from '../client';
import type { SettingsData } from '../types/settings.types';

export const settingsApi = {
  get: async () => await apiClient.get<SettingsData>('/api/v1/settings'),
  patch: async (data: SettingsData) =>
    await apiClient.patch<SettingsData>('/api/v1/settings', data),
};
