import axios, { type AxiosInstance, type InternalAxiosRequestConfig } from "axios";

const apiUrl = import.meta.env.VITE_API_URL as string;
export const apiClient: AxiosInstance = axios.create({
  baseURL: apiUrl,
  timeout: 10_000,
  headers: {
    "Content-Type": "application/json",
  }
});

apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

