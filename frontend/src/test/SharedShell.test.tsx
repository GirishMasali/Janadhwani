import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LanguageProvider } from '../i18n/LanguageContext';
import { NotificationProvider, useNotification } from '../components/ui/NotificationContext';
import { NotificationToast } from '../components/ui/NotificationToast';
import { ConfirmationDialog } from '../components/ui/ConfirmationDialog';
import { EmptyState } from '../components/ui/EmptyState';
import { LoadingSkeleton } from '../components/ui/LoadingSkeleton';
import { PageHeader } from '../components/ui/PageHeader';
import { GrievanceStatusBadge } from '../components/ui/GrievanceStatusBadge';
import { Header } from '../components/Header';
import { Footer } from '../components/Footer';

const ToastTrigger = () => {
  const { notify } = useNotification();
  return (
    <button
      type="button"
      data-testid="trigger-toast-btn"
      onClick={() => notify({ type: 'success', title: 'Saved', message: 'Status updated' })}
    >
      Trigger
    </button>
  );
};

describe('Phase 1 & Phase 2 Design System and Shared Shell', () => {
  beforeEach(() => {
    localStorage.clear();
    document.documentElement.dataset.textScale = 'normal';
    document.documentElement.dataset.contrast = 'normal';
  });

  it('renders Header with accessibility controls and toggles text scale and contrast', () => {
    render(
      <LanguageProvider>
        <MemoryRouter>
          <Header />
        </MemoryRouter>
      </LanguageProvider>
    );

    const textBtn = screen.getByTestId('a11y-text-size-btn');
    const contrastBtn = screen.getByTestId('a11y-contrast-btn');

    fireEvent.click(textBtn);
    expect(document.documentElement.dataset.textScale).toBe('large');

    fireEvent.click(contrastBtn);
    expect(document.documentElement.dataset.contrast).toBe('high');
  });

  it('renders Footer with verified helplines and without academic project badge', () => {
    render(
      <LanguageProvider>
        <MemoryRouter>
          <Footer />
        </MemoryRouter>
      </LanguageProvider>
    );

    expect(screen.getByText('1533')).toBeInTheDocument();
    expect(screen.getByText('1912')).toBeInTheDocument();
    expect(screen.getByText('1916')).toBeInTheDocument();
    expect(screen.getByText('112')).toBeInTheDocument();
    expect(screen.queryByText(/Final-Year B.E./i)).not.toBeInTheDocument();
  });

  it('renders and dismisses NotificationToast via NotificationProvider', () => {
    render(
      <NotificationProvider>
        <ToastTrigger />
        <NotificationToast />
      </NotificationProvider>
    );

    fireEvent.click(screen.getByTestId('trigger-toast-btn'));
    expect(screen.getByTestId('toast-success')).toBeInTheDocument();
    expect(screen.getByText('Status updated')).toBeInTheDocument();

    fireEvent.click(screen.getByLabelText('Dismiss notification'));
    expect(screen.queryByTestId('toast-success')).not.toBeInTheDocument();
  });

  it('renders ConfirmationDialog and invokes confirm/cancel callbacks', () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();

    render(
      <LanguageProvider>
        <ConfirmationDialog
          isOpen={true}
          title="Confirm Escalation"
          message="Escalate this grievance?"
          onConfirm={onConfirm}
          onCancel={onCancel}
        />
      </LanguageProvider>
    );

    expect(screen.getByTestId('confirmation-dialog')).toBeInTheDocument();
    fireEvent.click(screen.getByTestId('dialog-confirm-btn'));
    expect(onConfirm).toHaveBeenCalledTimes(1);

    fireEvent.click(screen.getByTestId('dialog-cancel-btn'));
    expect(onCancel).toHaveBeenCalledTimes(1);
  });

  it('renders EmptyState, LoadingSkeleton, PageHeader, and GrievanceStatusBadge', () => {
    render(
      <LanguageProvider>
        <PageHeader title="Test Page" subtitle="Subtitle" eyebrow="Ward Office" />
        <EmptyState title="No records" description="Nothing found" />
        <LoadingSkeleton variant="kpi" count={2} />
        <GrievanceStatusBadge status="in_progress" />
      </LanguageProvider>
    );

    expect(screen.getByText('Test Page')).toBeInTheDocument();
    expect(screen.getByText('No records')).toBeInTheDocument();
    expect(screen.getByLabelText('Loading metrics')).toBeInTheDocument();
    expect(screen.getByTestId('status-badge-in_progress')).toHaveTextContent('ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ');
  });
});
