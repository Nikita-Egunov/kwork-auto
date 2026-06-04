import { apiClient } from "../client";
import type { LoginRequest, LoginResponce } from "../types/auth.types";

export const auth = {
  login: async (data: LoginRequest) => {
    const resp = await apiClient.post<LoginResponce>('/api/v1/login', data)
    if (resp.data.success && resp.data.token) {
      localStorage.setItem('token', resp.data.token)
    }
    return resp.data
  }
}