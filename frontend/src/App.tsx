import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { LanguageProvider } from './i18n/LanguageContext';
import { Header } from './components/Header';
import { Footer } from './components/Footer';
import { LandingPage } from './pages/LandingPage';
import { SubmitComplaintPage } from './pages/SubmitComplaintPage';
import { TrackComplaintPage } from './pages/TrackComplaintPage';
import { AdminDashboardPage } from './pages/AdminDashboardPage';

const CitizenLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div className="civic-portal-layout">
    <Header />
    <main className="civic-main-content">{children}</main>
    <Footer />
  </div>
);

export const App: React.FC = () => {
  return (
    <LanguageProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/admin" element={<AdminDashboardPage />} />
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
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </LanguageProvider>
  );
};

export default App;
