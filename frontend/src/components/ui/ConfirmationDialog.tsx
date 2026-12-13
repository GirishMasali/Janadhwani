import React, { useEffect } from 'react';
import { AlertTriangle, X } from 'lucide-react';
import { useLanguage } from '../../i18n/LanguageContext';

interface ConfirmationDialogProps {
  isOpen: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  variant?: 'primary' | 'danger' | 'warning';
  isProcessing?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export const ConfirmationDialog: React.FC<ConfirmationDialogProps> = ({
  isOpen,
  title,
  message,
  confirmLabel,
  cancelLabel,
  variant = 'primary',
  isProcessing = false,
  onConfirm,
  onCancel,
}) => {
  const { t } = useLanguage();

  useEffect(() => {
    if (!isOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && !isProcessing) {
        onCancel();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, isProcessing, onCancel]);

  if (!isOpen) return null;

  return (
    <div
      className="dialog-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="confirm-dialog-title"
      onClick={() => !isProcessing && onCancel()}
      data-testid="confirmation-dialog"
    >
      <div className="dialog-card" onClick={(e) => e.stopPropagation()}>
        <div className="dialog-header">
          <div className={`dialog-icon-wrap dialog-icon-${variant}`}>
            <AlertTriangle size={20} aria-hidden="true" />
          </div>
          <h3 id="confirm-dialog-title" className="dialog-title">
            {title}
          </h3>
          <button
            type="button"
            className="dialog-close-btn"
            onClick={onCancel}
            disabled={isProcessing}
            aria-label={cancelLabel || t('dialog_cancel')}
          >
            <X size={18} aria-hidden="true" />
          </button>
        </div>

        <p className="dialog-message">{message}</p>

        <div className="dialog-actions">
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={onCancel}
            disabled={isProcessing}
            data-testid="dialog-cancel-btn"
          >
            {cancelLabel || t('dialog_cancel')}
          </button>
          <button
            type="button"
            className={`btn btn-sm ${
              variant === 'danger' ? 'btn-danger' : 'btn-primary'
            }`}
            onClick={onConfirm}
            disabled={isProcessing}
            data-testid="dialog-confirm-btn"
          >
            {confirmLabel || t('dialog_confirm')}
          </button>
        </div>
      </div>
    </div>
  );
};
