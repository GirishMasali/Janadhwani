import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { LanguageProvider } from './i18n/LanguageContext';
import { Header } from './components/Header';
import { Footer } from './components/Footer';
import { ErrorBoundary } from './components/ui/ErrorBoundary';
import { NotificationProvider } from './components/ui/NotificationContext';
import { NotificationToast } from './components/ui/NotificationToast';
import { LandingPage } from './pages/LandingPage';
import { SubmitComplaintPage } from './pages/SubmitComplaintPage';
import { TrackComplaintPage } from './pages/TrackComplaintPage';
import { CitizenAuthPage } from './pages/CitizenAuthPage';
import { CitizenDashboardPage } from './pages/CitizenDashboardPage';
import { MyGrievancesPage } from './pages/MyGrievancesPage';
import { AdminDashboardPage } from './pages/AdminDashboardPage';
import { OfficerLoginPage } from './pages/OfficerLoginPage';
import { OfficerProtectedRoute } from './components/OfficerProtectedRoute';

const CitizenLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div className="civic-portal-layout">
    <Header />
    <main id="main-content" className="civic-main-content" tabIndex={-1}>
      {children}
    </main>
    <Footer />
  </div>
);

export const App: React.FC = () => {
  return (
    <ErrorBoundary>
      <LanguageProvider>
        <NotificationProvider>
          <BrowserRouter>
            <NotificationToast />
            <Routes>
              <Route path="/login" element={<OfficerLoginPage />} />
              <Route
                path="/admin"
                element={
                  <OfficerProtectedRoute>
                    <AdminDashboardPage />
                  </OfficerProtectedRoute>
                }
              />
              <Route
                path="/"
                element={
                  <CitizenLayout>
                    <LandingPage />
                  </CitizenLayout>
                }
              />
              <Route
                path="/submit"
                element={
                  <CitizenLayout>
                    <SubmitComplaintPage />
                  </CitizenLayout>
                }
              />
              <Route
                path="/track"
                element={
                  <CitizenLayout>
                    <TrackComplaintPage />
                  </CitizenLayout>
                }
              />
              <Route
                path="/citizen/auth"
                element={
                  <CitizenLayout>
                    <CitizenAuthPage />
                  </CitizenLayout>
                }
              />
              <Route
                path="/citizen/dashboard"
                element={
                  <CitizenLayout>
                    <CitizenDashboardPage />
                  </CitizenLayout>
                }
              />
              <Route
                path="/citizen/grievances"
                element={
                  <CitizenLayout>
                    <MyGrievancesPage />
                  </CitizenLayout>
                }
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </NotificationProvider>
      </LanguageProvider>
    </ErrorBoundary>
  );
};

export default App;
