// components/ProtectedRoute.tsx
import { Navigate, Outlet } from 'react-router-dom';

export const ProtectedRoute = () => {
  const token = localStorage.getItem('token');
  
  if (!token) {
    // Если токена нет, перенаправляем на страницу логина
    return <Navigate to="/login" replace />;
  }
  
  // Если токен есть, рендерим дочерние компоненты
  return <Outlet />;
};