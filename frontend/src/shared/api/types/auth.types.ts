export interface LoginRequest {
  login: string
  password: string
}

export interface LoginResponce {
  message: string
  success: boolean
  token: string | null
  need_2fa: boolean | null
  error: string | null
}