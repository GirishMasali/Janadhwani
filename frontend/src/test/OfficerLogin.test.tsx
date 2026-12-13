import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from '../App';

describe('Janadhwani Ward Nodal Officer Authentication', () => {
  const originalFetch = globalThis.fetch;

  beforeEach(() => {
    localStorage.clear();
    sessionStorage.clear();
    window.history.pushState({}, 'Login', '/login');
  });

  afterEach(() => {
    globalThis.fetch = originalFetch;
    vi.restoreAllMocks();
  });

  it('renders Ward Nodal Officer login page by default in Kannada without exposing default credentials', () => {
    render(<App />);

    expect(screen.getByTestId('officer-login-page')).toBeInTheDocument();
    expect(screen.getByTestId('officer-login-card')).toBeInTheDocument();
    expect(screen.getByText('ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿ ಲಾಗಿನ್')).toBeInTheDocument();
    expect(screen.getByText(/ಅಧಿಕೃತ ಅಧಿಕಾರಿಗಳು ಮಾತ್ರ/)).toBeInTheDocument();
    expect(screen.getByTestId('officer-username-input')).toBeInTheDocument();
    expect(screen.getByTestId('officer-password-input')).toBeInTheDocument();
    expect(screen.getByTestId('officer-login-btn')).toBeInTheDocument();
    expect(screen.getByTestId('back-to-citizen-btn')).toBeInTheDocument();
    // Ensure default password is NOT leaked in the UI
    expect(screen.queryByText(/admin123/i)).not.toBeInTheDocument();
  });

  it('toggles language between Kannada and English on login page', () => {
    render(<App />);

    const langBtn = screen.getByTestId('login-language-toggle-btn');
    expect(langBtn).toHaveTextContent('English');

    fireEvent.click(langBtn);
    expect(screen.getByText('Ward Nodal Officer Login')).toBeInTheDocument();
    expect(screen.getByText(/Authorized Personnel Only/)).toBeInTheDocument();
    expect(screen.getByTestId('officer-login-btn')).toHaveTextContent('Secure Login →');
    expect(langBtn).toHaveTextContent('ಕನ್ನಡ');

    fireEvent.click(langBtn);
    expect(screen.getByText('ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿ ಲಾಗಿನ್')).toBeInTheDocument();
  });

  it('shows error message when backend rejects invalid credentials', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 401,
      json: async () => ({ detail: 'Invalid username or password.' }),
    } as any);

    render(<App />);

    fireEvent.change(screen.getByTestId('officer-username-input'), {
      target: { value: 'wrong_officer' },
    });
    fireEvent.change(screen.getByTestId('officer-password-input'), {
      target: { value: 'wrong_password' },
    });
    fireEvent.click(screen.getByTestId('officer-login-btn'));

    await waitFor(() => {
      expect(screen.getByTestId('officer-login-error')).toBeInTheDocument();
      expect(screen.getByTestId('officer-login-error')).toHaveTextContent(
        'ಅಮಾನ್ಯ ರುಜುವಾತುಗಳು. ವಾರ್ಡ್ ನೋಡಲ್ ಅಧಿಕಾರಿಗಳಿಗೆ ಮಾತ್ರ ಪ್ರವೇಶವಿದೆ'
      );
    });

    expect(sessionStorage.getItem('nodal_officer_authenticated')).toBeNull();
  });

  it('successfully logs in via backend auth endpoint and redirects to admin console', async () => {
    globalThis.fetch = vi.fn().mockImplementation(async (url: any) => {
      if (String(url).includes('/api/auth/login')) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            access_token: 'mock-jwt-officer-token',
            token_type: 'bearer',
            user: {
              id: 1,
              username: 'admin',
              full_name: 'Janadhwani System Administrator',
              role: 'admin',
              is_active: true,
            },
          }),
        } as any;
      }
      throw new Error('Offline fallback for dashboard stats');
    });

    render(<App />);

    fireEvent.change(screen.getByTestId('officer-username-input'), {
      target: { value: 'admin' },
    });
    fireEvent.change(screen.getByTestId('officer-password-input'), {
      target: { value: 'Admin@Janadhwani2026' },
    });
    fireEvent.click(screen.getByTestId('officer-login-btn'));

    await waitFor(() => {
      expect(sessionStorage.getItem('nodal_officer_authenticated')).toBe('true');
      expect(sessionStorage.getItem('nodal_officer_token')).toBe('mock-jwt-officer-token');
      expect(screen.getByTestId('admin-dashboard-page')).toBeInTheDocument();
    });
  });

  it('redirects unauthenticated access from /admin to /login', () => {
    window.history.pushState({}, 'Admin', '/admin');
    render(<App />);

    expect(screen.getByTestId('officer-login-page')).toBeInTheDocument();
    expect(screen.queryByTestId('admin-dashboard-page')).not.toBeInTheDocument();
  });

  it('allows logging out from admin dashboard and returns to login page', async () => {
    sessionStorage.setItem('nodal_officer_authenticated', 'true');
    sessionStorage.setItem('nodal_officer_token', 'mock-jwt-officer-token');
    window.history.pushState({}, 'Admin', '/admin');
    render(<App />);

    expect(screen.getByTestId('admin-dashboard-page')).toBeInTheDocument();

    fireEvent.click(screen.getByTestId('officer-logout-btn'));

    await waitFor(() => {
      expect(sessionStorage.getItem('nodal_officer_authenticated')).toBeNull();
      expect(sessionStorage.getItem('nodal_officer_token')).toBeNull();
      expect(screen.getByTestId('officer-login-page')).toBeInTheDocument();
    });
  });
});
