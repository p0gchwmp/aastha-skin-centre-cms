/**
 * Derma Dew — Privacy-Conscious, Consent-Aware Analytics Helper (Phase 6.6)
 *
 * Strict privacy rules:
 * - NEVER accepts or emits names, phone numbers, emails, chat transcripts,
 *   symptoms, medical concerns, or appointment notes.
 * - Only forwards to window.aasthaTrack / gtag when site analytics consent is enabled
 *   (document.body.dataset.analyticsEnabled === "true").
 * - NEVER labels a WhatsApp handoff as a confirmed booking or successful patient conversion.
 */

const ALLOWED_EVENTS = new Set([
  'dew_assistant_opened',
  'dew_guide_opened',
  'dew_consultation_interest',
  'dew_appointment_draft_started',
  'dew_appointment_draft_completed',
  'dew_whatsapp_handoff_initiated',
  'dew_clinic_contact_clicked',
]);

const ALLOWED_KEYS = new Set([
  'page_family',
  'trigger_source',
  'guide_category',
  'source',
  'clinic_branch',
  'input_mode',
  'has_preferred_date',
  'has_preferred_time',
  'handoff_status',
  'contact_method',
]);

export function normaliseAnalyticsBranch(raw) {
  const s = String(raw || '').trim().toLowerCase();
  if (s.includes('karan') || s.includes('amphalla')) return 'karan_nagar';
  if (s.includes('paloura')) return 'paloura';
  if (!s || s.includes('no preference') || s.includes('either')) return 'not_selected';
  return 'other';
}

export function trackDewEvent(eventName, rawPayload = {}) {
  if (!ALLOWED_EVENTS.has(eventName)) return null;

  const clean = {};
  for (const [key, val] of Object.entries(rawPayload || {})) {
    if (!ALLOWED_KEYS.has(key)) continue;
    if (key === 'clinic_branch') {
      clean[key] = normaliseAnalyticsBranch(val);
    } else if (typeof val === 'boolean') {
      clean[key] = val;
    } else {
      clean[key] = String(val || '').trim().slice(0, 48);
    }
  }

  if (eventName === 'dew_whatsapp_handoff_initiated') {
    clean.handoff_status = 'prepared_not_confirmed';
  }

  const record = {
    event: eventName,
    page_path: window.location.pathname,
    timestamp: new Date().toISOString(),
    params: clean,
  };

  // Sanitized local session ring-buffer for QA verification (zero PII)
  try {
    if (!Array.isArray(window.__aasthaDewAnalyticsLog)) {
      window.__aasthaDewAnalyticsLog = [];
    }
    window.__aasthaDewAnalyticsLog.push(record);
    if (window.__aasthaDewAnalyticsLog.length > 50) {
      window.__aasthaDewAnalyticsLog.shift();
    }
  } catch (_) {}

  document.dispatchEvent(new CustomEvent('aastha:dew-analytics', { detail: record }));

  // Consent-aware dispatch: only transmit to analytics when explicitly enabled on the page
  if (document.body?.dataset.analyticsEnabled === 'true' && typeof window.aasthaTrack === 'function') {
    window.aasthaTrack(eventName, clean);
  }

  return record;
}
