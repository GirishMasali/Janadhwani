import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from '../App';

describe('Janadhwani Citizen Frontend Workflow (Phase 10)', () => {
  beforeEach(() => {
    localStorage.clear();
    sessionStorage.clear();
    window.history.pushState({}, 'Test', '/');
  });

  it('renders Landing Page with role selection (Citizen vs Govt Officer) by default in Kannada', () => {
    render(<App />);

    // Brand title in Kannada
    expect(screen.getByText('ಜನಧ್ವನಿ')).toBeInTheDocument();
    expect(
      screen.getByText('ಕರ್ನಾಟಕ ಸಾರ್ವಜನಿಕ ಕುಂದುಕೊರತೆ ಬುದ್ಧಿವಂತ ನಿರ್ವಹಣಾ ವ್ಯವಸ್ಥೆ')
    ).toBeInTheDocument();

    // Navigation links in Kannada
    expect(screen.getByTestId('nav-home-link')).toHaveTextContent('ಮುಖಪುಟ');
    expect(screen.getByTestId('nav-submit-link')).toHaveTextContent('ಹೊಸ ದೂರು ಸಲ್ಲಿಸಿ');
    expect(screen.getByTestId('nav-track-link')).toHaveTextContent('ದೂರು ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ');
    expect(screen.getByTestId('nav-admin-link')).toHaveTextContent('ವಾರ್ಡ್ ಕಚೇರಿ');

    // Language toggle shows option to switch to English
    const langBtn = screen.getByTestId('language-toggle-btn');
    expect(langBtn).toHaveTextContent('English');

    // Landing Page Hero and Role Selection Cards
    expect(screen.getByTestId('landing-page')).toBeInTheDocument();
    expect(screen.getByText('ಜನಧ್ವನಿಗೆ ಸುಸ್ವಾಗತ')).toBeInTheDocument();
    expect(screen.getByTestId('card-citizen')).toBeInTheDocument();
    expect(screen.getByText('ನಾನು ಒಬ್ಬ ನಾಗರಿಕ')).toBeInTheDocument();
    expect(screen.getByTestId('card-official')).toBeInTheDocument();
    expect(screen.getByText('ನಾನು ಒಬ್ಬ ಸರ್ಕಾರಿ ಅಧಿಕಾರಿ')).toBeInTheDocument();

    // Clicking Citizen entry button navigates to submit page
    const enterCitizenBtn = screen.getByTestId('enter-citizen-btn');
    fireEvent.click(enterCitizenBtn);
    expect(screen.getByText('ಸಾರ್ವಜನಿಕ ಕುಂದುಕೊರತೆ ದಾಖಲಿಸಿ')).toBeInTheDocument();
  });

  it('switches between Kannada and English seamlessly on Landing Page', async () => {
    render(<App />);

    const langBtn = screen.getByTestId('language-toggle-btn');
    expect(langBtn).toHaveTextContent('English');

    // Toggle to English
    fireEvent.click(langBtn);

    expect(screen.getByText('Janadhwani')).toBeInTheDocument();
    expect(screen.getByText('Welcome to Janadhwani')).toBeInTheDocument();
    expect(screen.getByText('I am a Citizen')).toBeInTheDocument();
    expect(screen.getByText('I am a Govt Officer')).toBeInTheDocument();
    expect(screen.getByTestId('nav-home-link')).toHaveTextContent('Home');
    expect(screen.getByTestId('nav-submit-link')).toHaveTextContent('Submit Grievance');
    expect(screen.getByTestId('nav-track-link')).toHaveTextContent('Track Grievance');
    expect(screen.getByTestId('nav-admin-link')).toHaveTextContent('Ward Office');
    expect(langBtn).toHaveTextContent('ಕನ್ನಡ');

    // Toggle back to Kannada
    fireEvent.click(langBtn);
    expect(screen.getByText('ಜನಧ್ವನಿ')).toBeInTheDocument();
    expect(screen.getByText('ಜನಧ್ವನಿಗೆ ಸುಸ್ವಾಗತ')).toBeInTheDocument();
    expect(screen.getByTestId('nav-submit-link')).toHaveTextContent('ಹೊಸ ದೂರು ಸಲ್ಲಿಸಿ');
  });

  it('displays validation error if complaint text is too short on submit page', async () => {
    window.history.pushState({}, 'Test', '/submit');
    render(<App />);

    const submitBtn = screen.getByTestId('submit-btn');
    const textarea = screen.getByTestId('complaint-textarea');

    // Type less than 10 characters
    fireEvent.change(textarea, { target: { value: 'ನೀರಿಲ್ಲ' } });
    fireEvent.click(submitBtn);

    await waitFor(() => {
      expect(screen.getByTestId('form-error-msg')).toBeInTheDocument();
      expect(screen.getByTestId('form-error-msg')).toHaveTextContent(
        'ದಯವಿಟ್ಟು ನಿಮ್ಮ ದೂರನ್ನು ಕನಿಷ್ಠ 10 ಅಕ್ಷರಗಳಲ್ಲಿ ವಿವರವಾಗಿ ನಮೂದಿಸಿ.'
      );
    });
  });

  it('provides real-time AI preview for detected civic grievance entities', async () => {
    window.history.pushState({}, 'Test', '/submit');
    render(<App />);

    const textarea = screen.getByTestId('complaint-textarea');

    // Enter a realistic Kannada water grievance
    fireEvent.change(textarea, {
      target: {
        value: 'ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಲೈನ್ ಲೀಕೇಜ್ ಆಗಿದೆ ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ.',
      },
    });

    await waitFor(
      () => {
        expect(screen.getByTestId('ai-preview-card')).toBeInTheDocument();
      },
      { timeout: 1500 }
    );

    // Verify department identified as water_supply
    expect(screen.getByText(/ಜಲಮಂಡಳಿ ಮತ್ತು ಒಳಚರಂಡಿ/)).toBeInTheDocument();
  });

  it('voice recorder toggles recording state and simulates speech-to-text', async () => {
    window.history.pushState({}, 'Test', '/submit');
    render(<App />);

    const startVoiceBtn = screen.getByTestId('start-voice-btn');
    expect(startVoiceBtn).toBeInTheDocument();

    // Start voice recording
    fireEvent.click(startVoiceBtn);

    // Stop recording button appears
    const stopVoiceBtn = await screen.findByTestId('stop-voice-btn');
    expect(stopVoiceBtn).toBeInTheDocument();

    // Stop recording
    fireEvent.click(stopVoiceBtn);

    // Expect textarea to receive Kannada transcribed text
    await waitFor(
      () => {
        const textarea = screen.getByTestId('complaint-textarea') as HTMLTextAreaElement;
        expect(textarea.value.length).toBeGreaterThan(15);
      },
      { timeout: 2500 }
    );
  });

  it('completes the full citizen submission lifecycle and shows tracking confirmation', async () => {
    window.history.pushState({}, 'Test', '/submit');
    render(<App />);

    const textarea = screen.getByTestId('complaint-textarea');
    const wardSelect = screen.getByTestId('ward-select');
    const areaInput = screen.getByTestId('area-input');
    const submitBtn = screen.getByTestId('submit-btn');

    // Fill form
    fireEvent.change(textarea, {
      target: {
        value: 'ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿದ್ದು ವಾಹನ ಸಂಚಾರಕ್ಕೆ ತುಂಬಾ ಕಷ್ಟವಾಗುತ್ತಿದೆ, ಕೂಡಲೇ ಡಾಂಬರು ಹಾಕಿ.',
      },
    });
    fireEvent.change(wardSelect, { target: { value: '174' } });
    fireEvent.change(areaInput, { target: { value: 'Sector 2, HSR Layout' } });

    // Submit grievance
    fireEvent.click(submitBtn);

    // Wait for success card
    const successCard = await screen.findByTestId('success-card', {}, { timeout: 3000 });
    expect(successCard).toBeInTheDocument();
    expect(successCard).toHaveTextContent('ದೂರು ಯಶಸ್ವಿಯಾಗಿ ದಾಖಲಾಗಿದೆ!');

    // Check tracking ID
    const trackingId = screen.getByTestId('tracking-id-value');
    expect(trackingId.textContent).toMatch(/JD-2026-\d{4}/);

    // Test copy button
    const copyBtn = screen.getByTestId('copy-id-btn');
    fireEvent.click(copyBtn);
    expect(copyBtn).toHaveTextContent(/ನಕಲಿಸಲಾಗಿದೆ/);
  });

  it('navigates to tracking page and retrieves complaint status', async () => {
    render(<App />);

    // Click track navigation link
    const trackNav = screen.getByTestId('nav-track-link');
    fireEvent.click(trackNav);

    // Verify track page rendered
    expect(screen.getByTestId('track-page')).toBeInTheDocument();
    expect(screen.getByText('ದೂರಿನ ಸ್ಥಿತಿ ಪರಿಶೀಲನೆ')).toBeInTheDocument();

    // Search with an unknown ID
    const searchInput = screen.getByTestId('track-search-input');
    const searchBtn = screen.getByTestId('track-search-btn');

    fireEvent.change(searchInput, { target: { value: 'JD-INVALID-9999' } });
    fireEvent.click(searchBtn);

    await waitFor(() => {
      expect(screen.getByTestId('not-found-alert')).toBeInTheDocument();
    });
  });

  it('supports guided review confirmation before submission and renders Citizen Auth page', async () => {
    window.history.pushState({}, 'Test', '/submit');
    render(<App />);

    const textarea = screen.getByTestId('complaint-textarea');
    fireEvent.change(textarea, {
      target: {
        value: 'ನಮ್ಮ ವಾರ್ಡ್ ನಲ್ಲಿ ಕಸ ವಿಲೇವಾರಿ ಸಮಸ್ಯೆ ಇದೆ, ದಯವಿಟ್ಟು ತಕ್ಷಣ ಸ್ವಚ್ಛಗೊಳಿಸಿ.',
      },
    });

    fireEvent.click(screen.getByTestId('review-step-btn'));
    expect(screen.getByTestId('review-confirmation-panel')).toBeInTheDocument();
    expect(screen.getByTestId('confirm-submit-btn')).toBeInTheDocument();

    // Navigate to Citizen Auth page
    window.history.pushState({}, 'Auth', '/citizen/auth');
    render(<App />);
    expect(screen.getByTestId('citizen-auth-page')).toBeInTheDocument();
    fireEvent.click(screen.getByTestId('tab-citizen-register'));
    expect(screen.getByTestId('citizen-fullname-input')).toBeInTheDocument();
  });
});
