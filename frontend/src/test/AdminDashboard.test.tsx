import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from '../App';

describe('Janadhwani Admin Intelligence Dashboard (Phase 11)', () => {
  beforeEach(() => {
    localStorage.clear();
    sessionStorage.clear();
    sessionStorage.setItem('nodal_officer_authenticated', 'true');
    window.history.pushState({}, 'Admin', '/admin');
  });

  it('renders admin portal with bilingual header, KPI cards, and tabs', async () => {
    render(<App />);

    // Admin dashboard layout is loaded
    expect(screen.getByTestId('admin-dashboard-page')).toBeInTheDocument();
    expect(screen.getByTestId('admin-header')).toBeInTheDocument();

    // Verify tabs
    expect(screen.getByTestId('tab-overview')).toBeInTheDocument();
    expect(screen.getByTestId('tab-complaints')).toBeInTheDocument();
    expect(screen.getByTestId('tab-clusters')).toBeInTheDocument();

    // Verify KPI metrics
    await waitFor(() => {
      expect(screen.getByTestId('kpi-val-total')).toHaveTextContent('142');
      expect(screen.getByTestId('kpi-val-critical')).toHaveTextContent('9');
    });

    // Verify charts exist
    expect(screen.getByTestId('department-bar-chart')).toBeInTheDocument();
    expect(screen.getByTestId('urgency-donut-chart')).toBeInTheDocument();
  });

  it('toggles bilingual language on admin dashboard', async () => {
    render(<App />);

    const langBtn = screen.getByTestId('admin-language-toggle-btn');
    expect(langBtn).toBeInTheDocument();

    // Toggle language
    fireEvent.click(langBtn);

    // Verify language change reflected on tab
    await waitFor(() => {
      expect(screen.getByTestId('tab-overview')).toHaveTextContent('Overview & Analytics');
    });

    // Toggle back to Kannada
    fireEvent.click(langBtn);
    await waitFor(() => {
      expect(screen.getByTestId('tab-overview')).toHaveTextContent('ಮೇಲ್ನೋಟ & ಅಂಕಿಅಂಶ');
    });
  });

  it('switches to complaints tab and filters grievances by search keyword', async () => {
    render(<App />);

    // Switch to complaints tab
    const tabComplaints = screen.getByTestId('tab-complaints');
    fireEvent.click(tabComplaints);

    // Table container should be visible
    expect(screen.getByTestId('complaints-table-container')).toBeInTheDocument();

    // Wait for initial data to load
    await waitFor(() => {
      expect(screen.getByTestId('complaint-row-JD-2026-8801')).toBeInTheDocument();
      expect(screen.getByTestId('complaint-row-JD-2026-8802')).toBeInTheDocument();
    });

    // Search for Bellandur
    const searchInput = screen.getByTestId('complaints-search-input');
    fireEvent.change(searchInput, { target: { value: 'Bellandur' } });

    await waitFor(() => {
      expect(screen.getByTestId('complaint-row-JD-2026-8801')).toBeInTheDocument();
      expect(screen.queryByTestId('complaint-row-JD-2026-8802')).not.toBeInTheDocument();
    });
  });

  it('filters complaints by department dropdown', async () => {
    render(<App />);

    const tabComplaints = screen.getByTestId('tab-complaints');
    fireEvent.click(tabComplaints);

    // Wait for initial data to load
    await waitFor(() => {
      expect(screen.getByTestId('complaint-row-JD-2026-8801')).toBeInTheDocument();
      expect(screen.getByTestId('complaint-row-JD-2026-8802')).toBeInTheDocument();
    });

    const deptFilter = screen.getByTestId('filter-department-select');
    fireEvent.change(deptFilter, { target: { value: 'electricity' } });

    await waitFor(() => {
      expect(screen.getByTestId('complaint-row-JD-2026-8802')).toBeInTheDocument();
      expect(screen.queryByTestId('complaint-row-JD-2026-8801')).not.toBeInTheDocument();
    });
  });

  it('opens complaint deep-dive modal and inspects bilingual AI predictions', async () => {
    render(<App />);

    const tabComplaints = screen.getByTestId('tab-complaints');
    fireEvent.click(tabComplaints);

    await waitFor(() => {
      expect(screen.getByTestId('inspect-btn-JD-2026-8801')).toBeInTheDocument();
    });

    // Click inspect
    fireEvent.click(screen.getByTestId('inspect-btn-JD-2026-8801'));

    // Modal should open
    const modal = await screen.findByTestId('complaint-detail-modal');
    expect(modal).toBeInTheDocument();

    // Verify original Kannada text
    expect(screen.getByTestId('modal-original-text')).toHaveTextContent(
      'ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ೪ ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ'
    );

    // Verify clustered duplicate notice
    expect(screen.getByTestId('modal-duplicate-info')).toHaveTextContent(
      'CLUST-water_supply-150-a91f'
    );

    // Close modal
    fireEvent.click(screen.getByTestId('modal-close-btn'));
    await waitFor(() => {
      expect(screen.queryByTestId('complaint-detail-modal')).not.toBeInTheDocument();
    });
  });

  it('updates complaint status through the action modal', async () => {
    render(<App />);

    const tabComplaints = screen.getByTestId('tab-complaints');
    fireEvent.click(tabComplaints);

    await waitFor(() => {
      expect(screen.getByTestId('inspect-btn-JD-2026-8801')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByTestId('inspect-btn-JD-2026-8801'));

    // Select resolved status
    const statusSelect = await screen.findByTestId('modal-status-select');
    fireEvent.change(statusSelect, { target: { value: 'resolved' } });

    // Enter notes
    const notesInput = screen.getByTestId('modal-notes-input');
    fireEvent.change(notesInput, {
      target: { value: 'BWSSB maintenance team repaired broken valve.' },
    });

    // Save
    const saveBtn = screen.getByTestId('modal-save-btn');
    fireEvent.click(saveBtn);

    // Verify success banner appears
    await waitFor(() => {
      expect(screen.getByTestId('status-update-success')).toBeInTheDocument();
    });
  });

  it('switches to recurring problem clusters view and displays semantic clusters', async () => {
    render(<App />);

    const tabClusters = screen.getByTestId('tab-clusters');
    fireEvent.click(tabClusters);

    const clustersView = await screen.findByTestId('duplicate-clusters-view');
    expect(clustersView).toBeInTheDocument();

    // Verify cluster cards
    expect(
      screen.getByTestId('cluster-card-CLUST-water_supply-150-a91f')
    ).toBeInTheDocument();
    expect(
      screen.getByText('Bellandur Pipeline Burst')
    ).toBeInTheDocument();
    expect(
      screen.getByText('8 reports')
    ).toBeInTheDocument();
  });

  it('switches to ward hotspots tab and renders spatial severity hotspots', async () => {
    const origFetch = globalThis.fetch;
    globalThis.fetch = vi.fn().mockImplementation(async (url: any) => {
      if (String(url).includes('/api/locations/hotspots')) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            hotspots: [
              {
                ward: 'Ward 150 - Bellandur',
                ward_kn: 'ವಾರ್ಡ್ ೧೫೦ - ಬೆಳ್ಳಂದೂರು',
                area: 'Bellandur / Green Glen',
                total_complaints: 12,
                pending_complaints: 7,
                resolved_complaints: 5,
                critical_count: 3,
                high_count: 5,
                severity_index: 28.5,
                top_department: 'water_supply',
                top_department_kn: 'ಜಲಮಂಡಳಿ (BWSSB)',
                is_chronic: true,
              },
            ],
          }),
        } as any;
      }
      throw new Error('Offline fallback');
    });

    render(<App />);

    const tabLocations = screen.getByTestId('tab-locations');
    fireEvent.click(tabLocations);

    const hotspotsView = await screen.findByTestId('location-hotspots-view');
    expect(hotspotsView).toBeInTheDocument();

    // Verify hotspot cards and chronic flags
    await waitFor(() => {
      expect(screen.getByTestId('hotspot-card-0')).toBeInTheDocument();
    });
    expect(screen.getAllByTestId('chronic-tag').length).toBeGreaterThan(0);
    expect(screen.getByText(/Bellandur/i)).toBeInTheDocument();

    globalThis.fetch = origFetch;
  });

  it('switches to escalations and reports tabs', async () => {
    render(<App />);

    fireEvent.click(screen.getByTestId('tab-escalations'));
    expect(await screen.findByTestId('escalations-view')).toBeInTheDocument();

    fireEvent.click(screen.getByTestId('tab-reports'));
    expect(await screen.findByTestId('reports-analytics-view')).toBeInTheDocument();
    expect(screen.getByTestId('export-csv-btn')).toBeInTheDocument();
  });
});
