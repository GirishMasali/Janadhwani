export const en = {
  // Brand & Header
  app_name: 'Janadhwani',
  app_tagline: 'AI-Powered Karnataka Public Grievance Intelligence System',
  nav_submit: 'Submit Grievance',
  nav_track: 'Track Grievance',
  nav_admin: 'Official Login',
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
};
