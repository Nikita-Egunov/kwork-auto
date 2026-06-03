import { useState } from "react";
import type { LoginRequest } from "../types/auth.types";
import { auth } from "../endpoints/auth";
import { useNavigate } from "react-router-dom";

export const useAuth = () => {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()

  const login = async (data: LoginRequest) => {
    setIsLoading(true)
    setError(null)

    try {
      const resp = await auth.login(data)
      if (resp.token) {
        localStorage.setItem("token", resp.token)
        navigate('/')
      } else {
        throw new Error(
          resp.error || "Неизвестная ошибка",
        )
      }
      setIsLoading(false)
    } catch (error) {
      setIsLoading(false)
      setError(`${error}`)
    }
  }

  return {
    login,
    isLoading,
    error,
  }
}