import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';

interface OfficerProtectedRouteProps {
  children: React.ReactNode;
}

export const OfficerProtectedRoute: React.FC<OfficerProtectedRouteProps> = ({ children }) => {
  const location = useLocation();
  const isAuthenticated = sessionStorage.getItem('nodal_officer_authenticated') === 'true';

  if (!isAuthenticated) {
    // Redirect to officer login, preserving return URL
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
};
