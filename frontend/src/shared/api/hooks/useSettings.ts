import { useState } from 'react';
import { settingsApi } from '../endpoints/settings';
import { AxiosError } from 'axios';
import type { SettingsData } from '../types/settings.types';

export const useSettings = () => {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [settings, setSettings] = useState<SettingsData | null>(null);
  const [statusCode, setStatusCode] = useState<number | null>(null);
  const [isUpdateLoading, setIsUpdateLoading] = useState(false)

  const getSettings = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const resp = await settingsApi.get().catch((error) => {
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
      setSettings(resp.data);
    } catch (error: unknown) {
      if (error instanceof Error) {
        setError(error.message);
      } else if (error instanceof AxiosError) {
        setError(error.message);
        setStatusCode(error.status || null);
      } else {
        setError('An unknown error occurred');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const patchSettings = async (data: SettingsData) => {
    try {
      setIsUpdateLoading(true);
      setError(null);

      const resp = await settingsApi.patch(data).catch((error) => {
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
      setSettings(resp.data);
    } catch (error: unknown) {
      if (error instanceof Error) {
        setError(error.message);
      } else if (error instanceof AxiosError) {
        setError(error.message);
        setStatusCode(error.status || null);
      } else {
        setError('An unknown error occurred');
      }
    } finally {
      setIsUpdateLoading(false);
    }
  };

  return {
    isLoading,
    error,
    getSettings,
    patchSettings,
    settings,
    statusCode,
    isUpdateLoading,
  };
};
