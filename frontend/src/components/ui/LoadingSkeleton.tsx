import React from 'react';

interface LoadingSkeletonProps {
  variant?: 'card' | 'table' | 'kpi' | 'text';
  count?: number;
}

export const LoadingSkeleton: React.FC<LoadingSkeletonProps> = ({
  variant = 'card',
  count = 3,
}) => {
  const items = Array.from({ length: count });

  if (variant === 'kpi') {
    return (
      <div className="skeleton-kpi-grid" aria-busy="true" aria-label="Loading metrics">
        {items.map((_, idx) => (
          <div key={idx} className="skeleton-card">
            <div className="skeleton-line skeleton-sm" />
            <div className="skeleton-line skeleton-lg" />
            <div className="skeleton-line skeleton-md" />
          </div>
        ))}
      </div>
    );
  }

  if (variant === 'table') {
    return (
      <div className="skeleton-table" aria-busy="true" aria-label="Loading records">
        {items.map((_, idx) => (
          <div key={idx} className="skeleton-table-row">
            <div className="skeleton-line skeleton-sm" />
            <div className="skeleton-line skeleton-lg" />
            <div className="skeleton-line skeleton-md" />
            <div className="skeleton-line skeleton-sm" />
          </div>
        ))}
      </div>
    );
  }

  if (variant === 'text') {
    return (
      <div className="skeleton-text-group" aria-busy="true" aria-label="Loading content">
        {items.map((_, idx) => (
          <div key={idx} className="skeleton-line" />
        ))}
      </div>
    );
  }

  return (
    <div className="skeleton-card-grid" aria-busy="true" aria-label="Loading">
      {items.map((_, idx) => (
        <div key={idx} className="skeleton-card">
          <div className="skeleton-line skeleton-md" />
          <div className="skeleton-line" />
          <div className="skeleton-line skeleton-sm" />
        </div>
      ))}
    </div>
  );
};
