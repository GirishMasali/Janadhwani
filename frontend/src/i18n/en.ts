export const en = {
  // Brand & Header
  app_name: 'Janadhwani',
  app_tagline: 'AI-Powered Karnataka Public Grievance Intelligence System',
  nav_home: 'Home',
  nav_submit: 'Submit Grievance',
  nav_track: 'Track Grievance',
  nav_admin: 'Ward Office',
  switch_language: 'ಕನ್ನಡ',

  // Submission Page
  submit_title: 'Register Public Grievance',
  submit_subtitle: 'Submit your civic issue in Kannada via voice or text. Our AI intelligence system automatically classifies, prioritizes, and routes your grievance to the correct municipal authority.',
  label_complaint_text: 'Complaint Description (Kannada supported)',
  placeholder_complaint_text: 'Example: Drinking water supply has been stopped for the past 4 days in our area, pipeline is broken and leaking on the road. Please resolve immediately...',
  label_ward: 'Select Ward / Locality',
  select_ward_placeholder: '-- Select Ward --',
  label_area: 'Area / Landmark (Optional)',
  placeholder_area: 'e.g., 5th Main Road, Marathahalli',
  label_duration: 'Problem Duration',
  duration_today: 'Started today',
  duration_2_3_days: '2-3 days',
  duration_week: 'About 1 week',
  duration_month: 'More than 1 month',

  // Voice Input
  voice_button_start: 'Speak Grievance in Kannada',
  voice_button_stop: 'Stop Recording',
  voice_listening: 'Listening... Please speak clearly in Kannada',
  voice_mic_denied: 'Microphone permission was denied. Please enable microphone access in your browser settings.',
  voice_transcribed_success: 'Audio successfully transcribed to Kannada text',

  // AI Instant Detection / Preview
  ai_preview_title: 'AI Intelligence Preview',
  ai_detecting: 'Analyzing grievance...',
  ai_department: 'Identified Department',
  ai_category: 'Identified Category',
  ai_urgency: 'Predicted Urgency',
  ai_duplicate_alert: 'Notice: Similar complaints have been reported in this ward (Cluster: {cluster_id}). Your report is being grouped for prioritized municipal action.',

  // Action Buttons
  btn_submit: 'Submit Grievance',
  btn_submitting: 'Submitting...',
  btn_clear: 'Reset Form',

  // Success Modal
  success_title: 'Grievance Registered Successfully!',
  success_msg: 'Your grievance has been recorded and immediately routed to the designated municipal division.',
  label_tracking_id: 'Grievance Tracking ID',
  btn_copy: 'Copy ID',
  btn_copied: 'Copied!',
  btn_track_now: 'Track Status Now',
  btn_submit_another: 'Register Another Grievance',

  // Tracking Page
  track_title: 'Track Grievance Status',
  track_subtitle: 'Enter your Grievance Tracking ID to check real-time resolution stages and municipal actions.',
  placeholder_tracking_input: 'e.g., JD-2026-8891 or UUID',
  btn_search: 'Search Status',
  track_not_found: 'No grievance found for this tracking reference. Please check and try again.',

  // Status Labels
  status_registered: 'Registered',
  status_in_progress: 'In Progress',
  status_resolved: 'Resolved',
  status_rejected: 'Rejected',

  // Urgency Labels
  urgency_low: 'Low',
  urgency_medium: 'Medium',
  urgency_high: 'High',
  urgency_critical: 'Critical Emergency',

  // Departments (English)
  dept_water_supply: 'Bangalore Water Supply & Sewerage (BWSSB)',
  dept_electricity: 'Electricity Supply (BESCOM)',
  dept_roads: 'Roads & Infrastructure (BBMP)',
  dept_sanitation: 'Solid Waste Management & Sanitation',
  dept_street_lights: 'Street Lighting & Illumination',
  dept_public_transport: 'Public Transportation (BMTC/KSRTC)',
  dept_other: 'Other Civic Services',

  // Summary sections
  summary_kn_title: 'Extractive Summary (Kannada)',
  summary_en_title: 'Administrative Executive Summary (English)',

  // Validation
  err_required_text: 'Please describe your grievance in at least 10 characters.',
  err_api_failure: 'Error submitting grievance. Please try again in a few moments.',

  // Admin Dashboard
  admin_portal_title: 'Municipal Intelligence Dashboard',
  admin_portal_tagline: 'AI-Powered Public Grievance Analytics & Triage System',
  admin_tab_overview: 'Overview & Analytics',
  admin_tab_complaints: 'Grievance List & Actions',
  admin_tab_clusters: 'Recurring Issue Clusters',

  // KPI Cards
  kpi_total: 'Total Grievances',
  kpi_pending: 'Under Review',
  kpi_resolved: 'Resolved',
  kpi_critical: 'Critical Emergencies',
  kpi_duplicates: 'Duplicate Clusters',

  // Charts
  chart_department_title: 'Department Workload Distribution',
  chart_urgency_title: 'Urgency Level Distribution',
  chart_resolution_rate: 'Resolution Rate',

  // Table & Filters
  filter_all_departments: '-- All Departments --',
  filter_all_urgencies: '-- All Urgencies --',
  filter_all_statuses: '-- All Statuses --',
  filter_all_wards: '-- All Wards --',
  placeholder_search_complaints: 'Search by ID, area, or keywords...',
  th_tracking_id: 'Tracking ID',
  th_complaint_text: 'Grievance Summary',
  th_department: 'Department',
  th_urgency: 'Urgency',
  th_status: 'Current Status',
  th_ward: 'Ward',
  th_date: 'Submitted Date',
  th_actions: 'Actions',
  btn_inspect: 'Inspect',
  btn_update_status: 'Update Status',

  // Modal Detail
  modal_detail_title: 'Grievance Deep-Dive & Action Console',
  label_original_text: 'Original Citizen Grievance (Kannada)',
  label_ai_predictions: 'Automated AI Classifications',
  label_confidence: 'Model Confidence',
  label_duplicate_status: 'Duplicate Relationship',
  label_status_update: 'Transition Status',
  label_resolution_notes: 'Officer Action Notes / Resolution Log',
  placeholder_notes: 'Document municipal actions taken, team dispatched, or resolution notes...',
  btn_save_changes: 'Save & Update Status',
  btn_close: 'Close',
  status_updated_success: 'Grievance status updated successfully.',

  // Recurring clusters
  cluster_heading: 'Recurring Civic Problem Clusters',
  cluster_desc: 'Semantically grouped complaints representing identical root-cause civic failures across neighborhoods.',
  th_cluster_id: 'Cluster ID',
  th_cluster_name: 'Issue Description',
  th_cluster_count: 'Grouped Reports',
  th_cluster_ward: 'Ward / Area',
  btn_batch_resolve: 'Batch Action',

  // Location Hotspots & Spatial Analytics
  admin_tab_locations: 'Ward Hotspots',
  hotspots_title: 'Ward-Level Grievance Density & Hotspots',
  hotspots_subtitle: 'Spatial severity index and chronic recurring infrastructure failure analysis across BBMP wards.',
  th_severity_index: 'Severity Index',
  chronic_badge: 'Chronic Failure',

  // Officer Authentication
  officer_login_title: 'Ward Nodal Officer Login',
  officer_login_subtitle: 'Ward Office & Grievance Redressal Administration Portal',
  officer_login_restricted: 'Authorized Personnel Only',
  officer_username_label: 'Officer Username',
  officer_password_label: 'Officer Password',
  officer_login_btn: 'Secure Login →',
  officer_login_invalid: 'Invalid credentials. Only authorized Ward Nodal Officers may access (Username: admin).',
  officer_logout: 'Logout',
  back_to_portal: 'Back to Citizen Portal',

  // Phase 2 Shared Shell, Accessibility & Footer
  gov_portal_banner: 'Public Service Grievance Intelligence Portal • Karnataka',
  skip_to_content: 'Skip to main content',
  a11y_text_size: 'Text Size',
  a11y_high_contrast: 'High Contrast',
  nav_menu_toggle: 'Toggle navigation menu',
  status_acknowledged: 'Acknowledged',
  status_escalated: 'Escalated',
  status_closed: 'Closed',
  footer_about_title: 'About Janadhwani',
  footer_about_text: 'Bilingual Kannada-first public grievance intelligence platform supporting transparent civic triage and timely municipal resolution.',
  footer_links_title: 'Quick Services',
  footer_helplines_title: 'Civic Helplines',
  footer_policies_title: 'Policies & Accessibility',
  footer_privacy_text: 'Citizen privacy protected. Only essential grievance details are collected.',
  footer_accessibility_note: 'WCAG 2.2 AA oriented interface with Kannada Unicode support.',
  footer_copyright: '© 2026 Janadhwani Civic Grievance Platform. Built for Municipal Administration.',
  dialog_cancel: 'Cancel',
  dialog_confirm: 'Confirm',
  error_boundary_title: 'Something went wrong',
  error_boundary_desc: 'An unexpected display error occurred. Please reload or return to the homepage.',
  error_boundary_reload: 'Reload Page',
};
