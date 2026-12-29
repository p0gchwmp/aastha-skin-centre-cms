/**
 * Derma Dew — Dedicated Deterministic Appointment State Machine (Phase 6.6)
 *
 * - Runs strictly locally in browser session memory; NEVER forwards personal booking
 *   information (name, mobile, medical notes) to any hosted AI provider.
 * - Reuses the canonical window.AasthaAppointmentCore validator & WhatsApp message
 *   builder from appointment-form-controller.js (zero duplicate booking logic).
 * - Parses relative dates & times in Asia/Kolkata (IST, UTC+05:30).
 * - Validates requested times against verified Wagtail clinic & doctor schedules:
 *     * Public clinic hours (both branches): 10:00 AM–8:00 PM
 *     * Karan Nagar / Amphalla (Dr. Cheena Langer): 11:00 AM–3:00 PM
 *     * Paloura Chowk (Dr. Cheena Langer): 6:00 PM–8:00 PM
 * - Never invents live slots or claims an appointment is confirmed.
 */

import { normaliseMultilingualText } from './studio-v4-dew-nlp.js';
import { normaliseOrchestrationText } from './studio-v4-dew-orchestrator.js';

export const SENSITIVE_MEDICAL_CONDITION_RE =
  /\b(hiv\+?|hiv\s*positive|hiv\s*negative|hiv\s*status|aids\b|antiretroviral|\bart\s+(?:meds?|medication|therapy|regimen)\b|cd4\s*count|viral\s*load|hepatitis\s*[abc]|hbv|hcv|std|sti|syphilis|gonorrh\w*|chlamydia|genital\s+herpes|hsv[\s-]?[12]?|tuberculosis|\btb\s+(?:treatment|meds?|medication|patient)\b|cancer|carcinoma|melanoma|leukemia|lymphoma|chemo(?:therapy)?|radiotherapy|immunocompromised|immunosuppress\w*|organ\s+transplant|autoimmune|lupus|\bsle\b|rheumatoid\s+arthritis|diabetes|diabetic|insulin|thyroid|hypothyroid|hyperthyroid|pcod|pcos|pregnant|pregnancy|breastfeeding|lactating|bipolar|schizophrenia|psychiatric|antidepressant|lithium|isotretinoin|accutane|methotrexate|cyclosporine|azathioprine|biologic\b)\b|(?:एचआईवी|एड्स|हेपेटाइटिस|कैंसर|कीमोथेरेपी|गर्भवती|डायबिटीज|शुगर\s*की\s*बीमारी)/i;

export const PATIENT_RELATIONS = [
  { id: 'myself', label: 'Myself' },
  { id: 'mother', label: 'My mother' },
  { id: 'father', label: 'My father' },
  { id: 'child', label: 'My child' },
  { id: 'wife', label: 'My wife' },
  { id: 'husband', label: 'My husband' },
  { id: 'family_member', label: 'Another family member' },
];

export function relationIdToLabel(id) {
  return (PATIENT_RELATIONS.find(r => r.id === id) || PATIENT_RELATIONS[0]).label;
}

export function extractPatientRelationship(rawText) {
  const s = String(rawText || '').trim();
  if (!s) return null;
  if (/\b(?:for\s+my\s+|my\s+)(?:mother|mom|mummy|maa)\b/i.test(s)) return { relation: 'mother', isInstead: /\binstead\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  if (/\b(?:for\s+my\s+|my\s+)(?:father|dad|papa)\b/i.test(s)) return { relation: 'father', isInstead: /\binstead\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  if (/\b(?:for\s+my\s+|my\s+)(?:child|kid|son|daughter|baby|toddler)\b/i.test(s)) return { relation: 'child', isInstead: /\binstead\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  if (/\b(?:for\s+my\s+|my\s+)(?:wife|spouse)\b/i.test(s)) return { relation: 'wife', isInstead: /\binstead\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  if (/\b(?:for\s+my\s+|my\s+)(?:husband)\b/i.test(s)) return { relation: 'husband', isInstead: /\binstead\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  if (/\b(?:for\s+my\s+|my\s+)(?:sister|brother|grandmother|grandfather|parent|grandparent|relative|family\s+member)\b/i.test(s)) {
    return { relation: 'family_member', isInstead: /\binstead\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  }
  if (/\b(?:book\s+(?:it\s+)?for\s+me(?:\s+instead)?|for\s+myself(?:\s+instead)?|actually[, ]+.*for\s+me|this\s+(?:appointment|one)\s+is\s+for\s+me)\b/i.test(s)) {
    return { relation: 'myself', isInstead: /\binstead|actually\b/i.test(s), isAnother: /\b(another|also|second|separate)\b/i.test(s) };
  }
  return null;
}

export const DELIVERY_STATUS_LABELS = {
  prepared_draft: 'Prepared draft · On your device only',
  submitted_request: 'Submitted via WhatsApp · Not yet confirmed',
  received_request: 'Received by clinic · Pending confirmation',
  doctor_reviewed: 'Doctor reviewed',
};

export function getBranchTimeOptions(branch, cmsClinics = null) {
  const schedules = resolveLiveSchedules(cmsClinics);
  const b = String(branch || '').trim();
  const buildSlots = (startMin, endMin) => {
    const slots = [];
    for (let m = startMin; m < endMin; m += 30) {
      const h24 = Math.floor(m / 60);
      const mins = m % 60;
      const suffix = h24 >= 12 ? 'PM' : 'AM';
      const h12 = h24 % 12 || 12;
      slots.push(`${h12}:${String(mins).padStart(2, '0')} ${suffix}`);
    }
    return slots;
  };
  if (b === 'Karan Nagar') {
    const kn = schedules['Karan Nagar'];
    return ['Any available time', ...buildSlots(kn.doctorStartMin, kn.doctorEndMin)];
  }
  if (b === 'Paloura Chowk') {
    const pl = schedules['Paloura Chowk'];
    return ['Any available time', ...buildSlots(pl.doctorStartMin, pl.doctorEndMin)];
  }
  const kn = schedules['Karan Nagar'];
  const pl = schedules['Paloura Chowk'];
  return [
    'Any available time',
    ...buildSlots(kn.doctorStartMin, kn.doctorEndMin).filter((_, i) => i % 2 === 1 || i === 0),
    ...buildSlots(pl.doctorStartMin, pl.doctorEndMin),
  ];
}

export function extractConsultationContextFromUtterance(rawText) {
  const text = String(rawText || '').trim();
  if (!text) return {};
  const out = {};
  const concern = extractConcern(text);
  if (concern) out.primaryReason = concern;

  // Voluntarily mentioned duration / symptom narrative
  const durMatch = text.match(
    /(?:\b(?:for|since|past|last|over)\s+(?:\d+|a|one|two|three|four|five|six|several|few|many)\s+(?:days?|weeks?|months?|years?)\b|\b(?:persistent|recurring|painful|itchy|flaky|red|dark|severe|spreading|worsening|dry|oily|bumpy|rash|rashes|spots?|patches?|bumps?|breakouts?|lesions?|scaling|flaking)\b)/i
  );
  if (durMatch && !SENSITIVE_MEDICAL_CONDITION_RE.test(text)) {
    out.symptomsAndDuration = text.slice(0, 260);
  } else if (durMatch && SENSITIVE_MEDICAL_CONDITION_RE.test(text)) {
    // Strip sensitive medical disclosure clauses before populating non-sensitive symptom field
    const nonSensitivePart = text
      .split(/[.,;\n]+/)
      .filter(seg => seg.trim() && !SENSITIVE_MEDICAL_CONDITION_RE.test(seg))
      .join('. ')
      .trim();
    if (nonSensitivePart.length >= 6) {
      out.symptomsAndDuration = nonSensitivePart.slice(0, 260);
    }
  }

  // Voluntarily mentioned previously tried products or treatments
  const triedMatch = text.match(
    /\b(?:tried|using|used|applied|applying|took|taking|started|on)\s+([^.!?\n]{3,140})/i
  );
  if (triedMatch && triedMatch[1]) {
    const candidate = triedMatch[1].trim();
    if (
      !SENSITIVE_MEDICAL_CONDITION_RE.test(candidate) &&
      /\b(cream|gel|wash|cleanser|serum|lotion|ointment|oil|shampoo|tablet|antibiotic|steroid|peel|laser|remedy|salicylic|niacinamide|benzoyl|clindamycin|adapalene|retinol|tretinoin|ketoconazole|minoxidil|moisturiz|moisturis|sunscreen|product|medicine|treatment|otc|home\s+remedy|cerave|cetaphil|neutrogena|minimalist|betnovate)\b/i.test(
        candidate
      )
    ) {
      out.priorTreatments = candidate.slice(0, 220);
    }
  }

  // Voluntarily mentioned explicit question for Dr. Cheena Langer
  if (/\?/.test(text) && /\b(safe|interact|medication|treatment|option|help|manage|what\s+can|can\s+i|should\s+i|how\s+long)\b/i.test(text) && !SENSITIVE_MEDICAL_CONDITION_RE.test(text)) {
    out.questionsForDoctor = text.slice(0, 220);
  }

  // Sensitive underlying medical disclosure -> isolated strictly into RAM-only sensitiveNote!
  if (SENSITIVE_MEDICAL_CONDITION_RE.test(text)) {
    const sensSegs = text
      .split(/[.\n]+/)
      .filter(seg => SENSITIVE_MEDICAL_CONDITION_RE.test(seg))
      .map(s => s.trim())
      .filter(Boolean);
    out.sensitiveNote = (sensSegs.join('. ') || text).slice(0, 260);
    out.hasSensitiveDisclosure = true;
  }

  return out;
}

export const CANONICAL_CONCERNS = [
  'Acne or pimples',
  'Acne scars',
  'Pigmentation or melasma',
  'Hair fall or scalp concern',
  'Fungal infection',
  'Allergy, eczema or itching',
  'Psoriasis',
  'Vitiligo',
  'Nail concern',
  'Wart, mole or skin growth',
  'Laser hair reduction',
  'Aesthetic consultation',
  'Hair-transplant consultation',
  'Follow-up consultation',
  'Not sure — need a dermatologist assessment',
  'Other',
];

export const CLINIC_SCHEDULES = {
  'Karan Nagar': {
    label: 'Karan Nagar',
    clinicOpenMin: 10 * 60, // 10:00 AM
    clinicCloseMin: 20 * 60, // 8:00 PM
    doctorStartMin: 11 * 60, // 11:00 AM
    doctorEndMin: 15 * 60, // 3:00 PM
    doctorWindowLabel: '11:00 AM–3:00 PM',
    clinicHoursLabel: '10:00 AM–8:00 PM',
    suggestedTimes: ['11:30 AM', '12:30 PM', '2:00 PM'],
  },
  'Paloura Chowk': {
    label: 'Paloura Chowk',
    clinicOpenMin: 10 * 60,
    clinicCloseMin: 20 * 60,
    doctorStartMin: 18 * 60, // 6:00 PM
    doctorEndMin: 20 * 60, // 8:00 PM
    doctorWindowLabel: '6:00 PM–8:00 PM',
    clinicHoursLabel: '10:00 AM–8:00 PM',
    suggestedTimes: ['6:00 PM', '6:30 PM', '7:00 PM'],
  },
};

// ---------------------------------------------------------------------------
// Asia/Kolkata (IST) Date & Time Helpers
// ---------------------------------------------------------------------------

export function getNowIST(nowDate = new Date()) {
  try {
    const parts = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Asia/Kolkata',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      weekday: 'short',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    }).formatToParts(nowDate);
    const map = Object.fromEntries(parts.map(p => [p.type, p.value]));
    const weekdayNames = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    return {
      year: Number(map.year),
      month: Number(map.month),
      day: Number(map.day),
      weekday: weekdayNames.indexOf(map.weekday),
      hour: Number(map.hour) % 24,
      minute: Number(map.minute),
      isoDate: `${map.year}-${map.month}-${map.day}`,
    };
  } catch (_) {
    const utcMs = nowDate.getTime() + 330 * 60000;
    const d = new Date(utcMs);
    const y = d.getUTCFullYear();
    const m = String(d.getUTCMonth() + 1).padStart(2, '0');
    const day = String(d.getUTCDate()).padStart(2, '0');
    return {
      year: y,
      month: d.getUTCMonth() + 1,
      day: d.getUTCDate(),
      weekday: d.getUTCDay(),
      hour: d.getUTCHours(),
      minute: d.getUTCMinutes(),
      isoDate: `${y}-${m}-${day}`,
    };
  }
}

export function addDaysToIST(baseIsoDate, deltaDays) {
  const [y, m, d] = baseIsoDate.split('-').map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d + deltaDays));
  const yy = dt.getUTCFullYear();
  const mm = String(dt.getUTCMonth() + 1).padStart(2, '0');
  const dd = String(dt.getUTCDate()).padStart(2, '0');
  return `${yy}-${mm}-${dd}`;
}

export function formatReadableDateIST(isoDate) {
  if (!isoDate || !/^\d{4}-\d{2}-\d{2}$/.test(isoDate)) return '';
  const [y, m, d] = isoDate.split('-').map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
  return new Intl.DateTimeFormat('en-IN', {
    timeZone: 'UTC',
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(dt);
}

export function formatMinutes12h(totalMins) {
  if (typeof totalMins !== 'number' || Number.isNaN(totalMins)) return '';
  const h24 = Math.floor(totalMins / 60) % 24;
  const m = totalMins % 60;
  const suffix = h24 >= 12 ? 'PM' : 'AM';
  const h12 = h24 % 12 === 0 ? 12 : h24 % 12;
  return `${h12}:${String(m).padStart(2, '0')} ${suffix}`;
}

const WEEKDAY_MAP = {
  sunday: 0, sun: 0, ravivar: 0, itwar: 0,
  monday: 1, mon: 1, somvar: 1,
  tuesday: 2, tue: 2, tues: 2, mangalvar: 2,
  wednesday: 3, wed: 3, budhvar: 3,
  thursday: 4, thu: 4, thurs: 4, guruvar: 4,
  friday: 5, fri: 5, shukravar: 5,
  saturday: 6, sat: 6, shanivar: 6,
};

const MONTH_MAP = {
  jan: 1, january: 1, feb: 2, february: 2, mar: 3, march: 3,
  apr: 4, april: 4, may: 5, jun: 6, june: 6, jul: 7, july: 7,
  aug: 8, august: 8, sep: 9, sept: 9, september: 9,
  oct: 10, october: 10, nov: 11, november: 11, dec: 12, december: 12,
};

export function parseRelativeDateIST(text, nowDate = new Date()) {
  const ist = getNowIST(nowDate);
  const low = String(text || '').toLowerCase();

  if (/\b(day\s+after\s+tomorrow|parso|kaalketh)\b|परसों|کالکیٹھ/i.test(low)) {
    return { isoDate: addDaysToIST(ist.isoDate, 2), label: 'day after tomorrow' };
  }
  if (/\b(tomorrow|tmrw|tmr|kal|pagah)\b|कल|پگاہ/i.test(low)) {
    return { isoDate: addDaysToIST(ist.isoDate, 1), label: 'tomorrow' };
  }
  if (/\b(today|tonight|this\s+evening|this\s+afternoon|this\s+morning|aaj|az)\b|आज|اَز/i.test(low)) {
    return { isoDate: ist.isoDate, label: 'today' };
  }

  // ISO YYYY-MM-DD
  const isoMatch = low.match(/\b(20\d{2})-(\d{1,2})-(\d{1,2})\b/);
  if (isoMatch) {
    const iso = `${isoMatch[1]}-${String(isoMatch[2]).padStart(2, '0')}-${String(isoMatch[3]).padStart(2, '0')}`;
    return { isoDate: iso, label: iso };
  }

  // DD/MM/YYYY or DD-MM-YYYY
  const dmyMatch = low.match(/\b(\d{1,2})[\/\-](\d{1,2})[\/\-](20\d{2})\b/);
  if (dmyMatch) {
    const iso = `${dmyMatch[3]}-${String(dmyMatch[2]).padStart(2, '0')}-${String(dmyMatch[1]).padStart(2, '0')}`;
    return { isoDate: iso, label: iso };
  }

  // "29 Dec" / "Dec 29" / "29th December"
  const dmText = low.match(/\b(\d{1,2})(?:st|nd|rd|th)?\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b/i);
  const mdText = low.match(/\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+(\d{1,2})(?:st|nd|rd|th)?\b/i);
  if (dmText || mdText) {
    const day = Number(dmText ? dmText[1] : mdText[2]);
    const monKey = (dmText ? dmText[2] : mdText[1]).toLowerCase();
    const month = MONTH_MAP[monKey];
    if (month && day >= 1 && day <= 31) {
      let year = ist.year;
      let candidate = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
      if (candidate < ist.isoDate) {
        year += 1;
        candidate = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
      }
      return { isoDate: candidate, label: formatReadableDateIST(candidate) };
    }
  }

  // "next Sunday", "this Friday", "on Monday"
  const wdMatch = low.match(/\b(next|this|coming|on)?\s*(sunday|sun|monday|mon|tuesday|tues?|wednesday|wed|thursday|thurs?|friday|fri|saturday|sat|ravivar|somvar|mangalvar|budhvar|guruvar|shukravar|shanivar)\b/i);
  if (wdMatch) {
    const modifier = (wdMatch[1] || '').toLowerCase();
    const targetDay = WEEKDAY_MAP[wdMatch[2].toLowerCase()];
    if (typeof targetDay === 'number') {
      let diff = (targetDay - ist.weekday + 7) % 7;
      if (diff === 0) diff = 7;
      if (modifier === 'next' && diff <= 2) diff += 7;
      return { isoDate: addDaysToIST(ist.isoDate, diff), label: `${modifier ? modifier + ' ' : ''}${wdMatch[2]}` };
    }
  }

  return null;
}

export function parseTimeExpression(text) {
  const low = String(text || '').toLowerCase();

  // Explicit 12h time like "7 AM", "7:30 pm", "6pm", "11:15 a.m."
  const m12 = low.match(/\b(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*(a\.?\s*m\.?|p\.?\s*m\.?)\b/i);
  if (m12) {
    let h = Number(m12[1]);
    const min = Number(m12[2] || 0);
    const isPm = m12[3].toLowerCase().startsWith('p');
    if (isPm && h !== 12) h += 12;
    if (!isPm && h === 12) h = 0;
    const total = h * 60 + min;
    return { minutes: total, display: formatMinutes12h(total), bucket: total < 12 * 60 ? 'Morning' : total < 17 * 60 ? 'Afternoon' : 'Evening' };
  }

  // Explicit 24h time like "18:30" or "07:00"
  const m24 = low.match(/\b([01]?\d|2[0-3]):([0-5]\d)\b/);
  if (m24) {
    const h = Number(m24[1]);
    const min = Number(m24[2]);
    const total = h * 60 + min;
    return { minutes: total, display: formatMinutes12h(total), bucket: total < 12 * 60 ? 'Morning' : total < 17 * 60 ? 'Afternoon' : 'Evening' };
  }

  // Hindi/Hinglish "7 baje subah / shaam"
  const hindiTime = low.match(/\b(1[0-2]|0?[1-9])\s*(?:baje|बजे)\s*(subah|morning|dopahar|afternoon|shaam|sham|evening|raat|night)?/i);
  if (hindiTime) {
    let h = Number(hindiTime[1]);
    const part = (hindiTime[2] || '').toLowerCase();
    if (/shaam|sham|evening|raat|night/.test(part) && h < 12) h += 12;
    else if (/dopahar|afternoon/.test(part) && h < 7) h += 12;
    const total = h * 60;
    return { minutes: total, display: formatMinutes12h(total), bucket: total < 12 * 60 ? 'Morning' : total < 17 * 60 ? 'Afternoon' : 'Evening' };
  }

  // Broad periods
  if (/\b(this\s+)?evening\b|\bshaam\b|\bsham\b|शाम/i.test(low)) {
    return { minutes: 18 * 60 + 30, display: 'Evening (6:00 PM–8:00 PM)', bucket: 'Evening', isBroad: true };
  }
  if (/\b(this\s+)?afternoon\b|\bdopahar\b|दोपहर/i.test(low)) {
    return { minutes: 13 * 60, display: 'Afternoon (12:00 PM–3:00 PM)', bucket: 'Afternoon', isBroad: true };
  }
  if (/\b(this\s+)?morning\b|\bsubah\b|सुबह/i.test(low)) {
    return { minutes: 11 * 60 + 30, display: 'Morning (11:00 AM–12:00 PM)', bucket: 'Morning', isBroad: true };
  }
  if (/\bany\s+(available\s+)?time\b/i.test(low)) {
    return { minutes: null, display: 'Any available time', bucket: 'Any available time', isBroad: true };
  }
  return null;
}

export function extractBranch(text) {
  const low = normaliseMultilingualText(text).toLowerCase();
  if (/\b(paloura|palora|top\s+paloura)\b/i.test(low)) return 'Paloura Chowk';
  if (/\b(karan\s*nagar|amphalla|amphala)\b/i.test(low)) return 'Karan Nagar';
  if (/\b(either\s+branch|no\s+preference|any\s+branch|whichever)\b/i.test(low)) return 'No preference';
  return '';
}

export function extractConcern(text) {
  const low = normaliseMultilingualText(text).toLowerCase();
  const rules = [
    [/\bacne\s+scar|scar|gaddhe|pits\b/i, 'Acne scars'],
    [/\bacne|pimple|muhase|breakout\b/i, 'Acne or pimples'],
    [/\bmelasma|melazma|pigment|jhaiya|dark\s+spots|freckles\b/i, 'Pigmentation or melasma'],
    [/\bhair\s*transplant|ganjapan\b/i, 'Hair-transplant consultation'],
    [/\bhair\s*fall|hairfall|baal|scalp|dandruff|alopecia|thinning\b/i, 'Hair fall or scalp concern'],
    [/\bfungal|ringworm|daad\b/i, 'Fungal infection'],
    [/\beczema|allergy|itch|khujli|rash|hives|urticaria\b/i, 'Allergy, eczema or itching'],
    [/\bpsoriasis\b/i, 'Psoriasis'],
    [/\bvitiligo|safed\s+daag\b/i, 'Vitiligo'],
    [/\bnail|toenail\b/i, 'Nail concern'],
    [/\bwart|mole|skin\s+tag|spot\s+on|mark\s+on|growth|massa\b/i, 'Wart, mole or skin growth'],
    [/\blaser\s*hair|unwanted\s*hair\b/i, 'Laser hair reduction'],
    [/\bhydrafacial|botox|filler|hifu|peel|anti[\s-]?age|glow|aesthetic\b/i, 'Aesthetic consultation'],
    [/\bfollow[\s-]?up\b/i, 'Follow-up consultation'],
    [/\bnot\s+sure|don'?t\s+know\s+what\s+treatment|general\s+check\b/i, 'Not sure — need a dermatologist assessment'],
  ];
  for (const [re, label] of rules) {
    if (re.test(low)) return label;
  }
  return '';
}

export function extractPersonalFieldsFromBookingReply(text) {
  const result = {};
  const raw = String(text || '').trim();
  const phoneMatch = raw.match(/(?:\+?91[\s\-]?)?([6-9]\d{9})\b/);
  if (phoneMatch) result.mobile = phoneMatch[1];

  const nameMatch = raw.match(/(?:my\s+name\s+is|name\s*[:\-]\s*|i'?m\s+|i\s+am\s+|mera\s+naam\s+)([A-Za-z][A-Za-z\s.'-]{1,36})/i);
  if (nameMatch) {
    const candidate = nameMatch[1]
      .replace(/\b(and|my|phone|mobile|number|is|at|for|in|tomorrow|today|paloura|karan|hurt|worried|nervous|looking|calling|booking|requesting)\b.*$/i, '')
      .trim();
    if (candidate.length >= 2 && !/\d/.test(candidate)) {
      result.name = candidate;
    }
  } else if (phoneMatch) {
    // Handles compact replies like "Aarav Sharma, 9876543210"
    const before = raw.slice(0, phoneMatch.index).replace(/[,;\-:|]+$/g, '').trim();
    if (/^[A-Za-z]+(?:\s+[A-Za-z.'-]+){0,3}$/.test(before) && before.length >= 2 && !/^(call|phone|mobile|number|my|book|hi|hello|please)$/i.test(before)) {
      result.name = before;
    }
  }
  return result;
}

// ---------------------------------------------------------------------------
// Schedule Validation Against Verified Wagtail Clinic & Doctor Timings
// ---------------------------------------------------------------------------

function resolveLiveSchedules(cmsClinics = null) {
  if (!Array.isArray(cmsClinics) || !cmsClinics.length) return CLINIC_SCHEDULES;
  const resolved = { ...CLINIC_SCHEDULES };
  for (const c of cmsClinics) {
    const isKaran = /karan/i.test(`${c.slug || ''} ${c.name || ''}`);
    const isPaloura = /paloura/i.test(`${c.slug || ''} ${c.name || ''}`);
    const key = isKaran ? 'Karan Nagar' : isPaloura ? 'Paloura Chowk' : c.name;
    if (!key) continue;
    const base = resolved[key] || CLINIC_SCHEDULES['Karan Nagar'];
    const sched = c.schedule || {};
    resolved[key] = {
      ...base,
      label: c.name || key,
      clinicOpenMin: typeof sched.clinicOpenMin === 'number' ? sched.clinicOpenMin : base.clinicOpenMin,
      clinicCloseMin: typeof sched.clinicCloseMin === 'number' ? sched.clinicCloseMin : base.clinicCloseMin,
      doctorStartMin: typeof sched.doctorStartMin === 'number' ? sched.doctorStartMin : base.doctorStartMin,
      doctorEndMin: typeof sched.doctorEndMin === 'number' ? sched.doctorEndMin : base.doctorEndMin,
      doctorWindowLabel: String(c.doctorHours || base.doctorWindowLabel).replace(/\s*\(confirm.*?\)/i, '').trim() || base.doctorWindowLabel,
      clinicHoursLabel: String(c.clinicHours || base.clinicHoursLabel).trim() || base.clinicHoursLabel,
    };
  }
  return resolved;
}

export function validateSchedule(branch, parsedTime, cmsClinics = null) {
  if (!parsedTime || parsedTime.minutes == null) {
    return { status: 'ok', message: '', suggestedBranch: '', suggestedOptions: [] };
  }
  const schedules = resolveLiveSchedules(cmsClinics);
  const karan = schedules['Karan Nagar'];
  const paloura = schedules['Paloura Chowk'];
  const mins = parsedTime.minutes;
  const timeLabel = parsedTime.display;

  const minOpen = Math.min(karan.clinicOpenMin, paloura.clinicOpenMin);
  const maxClose = Math.max(karan.clinicCloseMin, paloura.clinicCloseMin);

  // Outside overall clinic hours
  if (mins < minOpen || mins > maxClose) {
    return {
      status: 'outside_clinic_hours',
      timeLabel,
      message:
        `${timeLabel} is outside Aastha's published clinic hours (${karan.clinicHoursLabel}). ` +
        `Dr. Cheena Langer's published consultation slots are ${karan.doctorWindowLabel} at Karan Nagar / Amphalla and ${paloura.doctorWindowLabel} at Paloura Chowk. ` +
        `Note that published hours do not confirm live availability — reception confirms every slot.`,
      suggestedOptions: [
        { label: `Karan Nagar · ${karan.suggestedTimes[0]}`, branch: 'Karan Nagar', time: karan.suggestedTimes[0] },
        { label: `Karan Nagar · ${karan.suggestedTimes[2] || karan.suggestedTimes[1]}`, branch: 'Karan Nagar', time: karan.suggestedTimes[2] || karan.suggestedTimes[1] },
        { label: `Paloura Chowk · ${paloura.suggestedTimes[1] || paloura.suggestedTimes[0]}`, branch: 'Paloura Chowk', time: paloura.suggestedTimes[1] || paloura.suggestedTimes[0] },
        { label: `Paloura Chowk · ${paloura.suggestedTimes[2] || paloura.suggestedTimes[0]}`, branch: 'Paloura Chowk', time: paloura.suggestedTimes[2] || paloura.suggestedTimes[0] },
      ],
    };
  }

  const inKaranDoctor = mins >= karan.doctorStartMin && mins <= karan.doctorEndMin;
  const inPalouraDoctor = mins >= paloura.doctorStartMin && mins <= paloura.doctorEndMin;

  if (branch === 'Karan Nagar' && !inKaranDoctor) {
    return {
      status: 'outside_branch_doctor_hours',
      timeLabel,
      suggestedBranch: inPalouraDoctor ? 'Paloura Chowk' : '',
      message: inPalouraDoctor
        ? `${timeLabel} is outside Dr. Cheena Langer's published Karan Nagar slot (${karan.doctorWindowLabel}), though she consults at Paloura Chowk from ${paloura.doctorWindowLabel}. Would you like to switch to Paloura Chowk at ${timeLabel}, or choose a Karan Nagar time between ${karan.doctorWindowLabel}?`
        : `${timeLabel} is outside Dr. Cheena Langer's published Karan Nagar consultation window (${karan.doctorWindowLabel}). Please pick a time between ${karan.doctorWindowLabel} for Karan Nagar, or ${paloura.doctorWindowLabel} for Paloura Chowk.`,
      suggestedOptions: [
        ...(inPalouraDoctor ? [{ label: `Switch to Paloura · ${timeLabel}`, branch: 'Paloura Chowk', time: timeLabel }] : []),
        { label: `Karan Nagar · ${karan.suggestedTimes[0]}`, branch: 'Karan Nagar', time: karan.suggestedTimes[0] },
        { label: `Karan Nagar · ${karan.suggestedTimes[2] || karan.suggestedTimes[1]}`, branch: 'Karan Nagar', time: karan.suggestedTimes[2] || karan.suggestedTimes[1] },
      ],
    };
  }

  if (branch === 'Paloura Chowk' && !inPalouraDoctor) {
    return {
      status: 'outside_branch_doctor_hours',
      timeLabel,
      suggestedBranch: inKaranDoctor ? 'Karan Nagar' : '',
      message: inKaranDoctor
        ? `${timeLabel} is outside Dr. Cheena Langer's published Paloura Chowk slot (${paloura.doctorWindowLabel}), though she consults at Karan Nagar / Amphalla from ${karan.doctorWindowLabel}. Would you like to switch to Karan Nagar at ${timeLabel}, or pick a Paloura evening time between ${paloura.doctorWindowLabel}?`
        : `${timeLabel} is outside Dr. Cheena Langer's published Paloura Chowk consultation window (${paloura.doctorWindowLabel}). Please pick a time in ${paloura.doctorWindowLabel} for Paloura, or ${karan.doctorWindowLabel} for Karan Nagar.`,
      suggestedOptions: [
        ...(inKaranDoctor ? [{ label: `Switch to Karan Nagar · ${timeLabel}`, branch: 'Karan Nagar', time: timeLabel }] : []),
        { label: `Paloura Chowk · ${paloura.suggestedTimes[0]}`, branch: 'Paloura Chowk', time: paloura.suggestedTimes[0] },
        { label: `Paloura Chowk · ${paloura.suggestedTimes[2] || paloura.suggestedTimes[1]}`, branch: 'Paloura Chowk', time: paloura.suggestedTimes[2] || paloura.suggestedTimes[1] },
      ],
    };
  }

  // No branch yet, but time is in the gap between doctor windows
  if (!inKaranDoctor && !inPalouraDoctor) {
    return {
      status: 'outside_doctor_hours',
      timeLabel,
      message:
        `Both clinics are open ${karan.clinicHoursLabel}, but ${timeLabel} falls outside Dr. Cheena Langer's published consultation windows ` +
        `(Karan Nagar: ${karan.doctorWindowLabel}; Paloura Chowk: ${paloura.doctorWindowLabel}). Would you like to choose one of those windows?`,
      suggestedOptions: [
        { label: `Karan Nagar · ${karan.suggestedTimes[2] || karan.suggestedTimes[0]}`, branch: 'Karan Nagar', time: karan.suggestedTimes[2] || karan.suggestedTimes[0] },
        { label: `Paloura Chowk · ${paloura.suggestedTimes[0]}`, branch: 'Paloura Chowk', time: paloura.suggestedTimes[0] },
        { label: `Paloura Chowk · ${paloura.suggestedTimes[2] || paloura.suggestedTimes[1]}`, branch: 'Paloura Chowk', time: paloura.suggestedTimes[2] || paloura.suggestedTimes[1] },
      ],
    };
  }

  return {
    status: 'ok',
    timeLabel,
    inferredBranch: !branch ? (inPalouraDoctor ? 'Paloura Chowk' : 'Karan Nagar') : '',
    message: '',
    suggestedOptions: [],
  };
}

// ---------------------------------------------------------------------------
// Shared Core Bridge (reuses window.AasthaAppointmentCore)
// ---------------------------------------------------------------------------

let _fallbackLastSig = '';
let _fallbackLastTs = 0;

export function getSharedAppointmentCore() {
  if (typeof window !== 'undefined' && window.AasthaAppointmentCore) {
    return window.AasthaAppointmentCore;
  }
  // Identical fallback if script order differs in a test harness
  return {
    getTodayIST: () => getNowIST().isoDate,
    validateDraft: (draft = {}) => {
      const errors = {};
      const name = String(draft.name || '').trim();
      const mobile = String(draft.mobile || '').replace(/\D/g, '').slice(0, 10);
      const clinic = String(draft.clinic || '').trim();
      if (!name || name.length < 2) errors.name = 'Please enter your full name.';
      if (!/^\d{10}$/.test(mobile)) errors.mobile = 'Enter a valid 10-digit mobile number.';
      if (!clinic) errors.clinic = 'Please select a preferred clinic branch.';
      if (draft.requireConsent && !draft.consent) errors.consent = 'Please confirm consent.';
      return {
        valid: Object.keys(errors).length === 0,
        errors,
        normalised: {
          name,
          mobile,
          clinic: clinic || 'No preference',
          concern: String(draft.concern || '').trim() || 'Not sure — need a dermatologist assessment',
          date: String(draft.date || '').trim(),
          time: String(draft.time || '').trim() || 'Any available time',
          message: String(draft.message || '').trim(),
          consent: Boolean(draft.consent),
        },
      };
    },
    buildMessageLines: (draft = {}) => [
      'Appointment request — Aastha Skin Centre',
      `Name: ${draft.name || ''}`,
      `Mobile: ${draft.mobile || ''}`,
      `Clinic: ${draft.clinic || 'No preference'}`,
      draft.concern ? `Concern: ${draft.concern}` : '',
      draft.date ? `Preferred date: ${draft.date}` : '',
      `Preferred time: ${draft.time || 'Any available time'}`,
      '',
      'Submitting this form requests an appointment. It is confirmed only after the clinic contacts you.',
    ].filter(Boolean),
    buildWhatsAppUrl: (draft = {}) => {
      const lines = [
        'Appointment request — Aastha Skin Centre',
        `Name: ${draft.name || ''}`,
        `Mobile: ${draft.mobile || ''}`,
        `Clinic: ${draft.clinic || 'No preference'}`,
        draft.concern ? `Concern: ${draft.concern}` : '',
        draft.date ? `Preferred date: ${draft.date}` : '',
        `Preferred time: ${draft.time || 'Any available time'}`,
        '',
        'Submitting this form requests an appointment. It is confirmed only after the clinic contacts you.',
      ].filter(Boolean);
      return `https://wa.me/917006613362?text=${encodeURIComponent(lines.join('\n'))}`;
    },
    openWhatsAppRequest: (draft = {}, source = 'derma_dew_concierge') => {
      const lines = [
        'Appointment request — Aastha Skin Centre',
        `Name: ${draft.name || ''}`,
        `Mobile: ${draft.mobile || ''}`,
        `Clinic: ${draft.clinic || 'No preference'}`,
        draft.concern ? `Concern: ${draft.concern}` : '',
        draft.date ? `Preferred date: ${draft.date}` : '',
        `Preferred time: ${draft.time || 'Any available time'}`,
        '',
        'Submitting this form requests an appointment. It is confirmed only after the clinic contacts you.',
      ].filter(Boolean);
      const url = `https://wa.me/917006613362?text=${encodeURIComponent(lines.join('\n'))}`;
      const sig = `${draft.clinic || ''}|${draft.mobile || ''}|${draft.date || ''}|${draft.time || ''}`;
      const nowMs = Date.now();
      if (sig === _fallbackLastSig && nowMs - _fallbackLastTs < 2000) {
        return { opened: false, debounced: true, url, lines };
      }
      _fallbackLastSig = sig;
      _fallbackLastTs = nowMs;
      let receptionPromise = null;
      if (typeof document !== 'undefined' && document.body?.dataset?.receptionCaptureEnabled === 'true') {
        let h = 2166136261;
        for (let i = 0; i < sig.length; i++) {
          h ^= sig.charCodeAt(i);
          h = Math.imul(h, 16777619);
        }
        const idempotencyKey = `ast-${getNowIST().isoDate.replace(/-/g, '')}-${(h >>> 0).toString(36)}`;
        receptionPromise = fetch('/__appointment-request/submit/', {
          method: 'POST',
          credentials: 'same-origin',
          keepalive: true,
          headers: {
            'Content-Type': 'application/json',
            'Idempotency-Key': idempotencyKey,
          },
          body: JSON.stringify({
            name: String(draft.name || '').trim(),
            mobile: String(draft.mobile || '').replace(/\D/g, '').slice(0, 10),
            clinic: String(draft.clinic || '').trim() || 'No preference',
            date: String(draft.date || '').trim(),
            time: String(draft.time || '').trim() || 'Any available time',
            concern: String(draft.concern || '').trim() || 'Not sure — need a dermatologist assessment',
            source: source === 'derma_dew_concierge' ? 'derma_dew' : 'website_form',
            whatsappPrepared: true,
            consent: true,
            idempotencyKey,
          }),
        })
          .then(r => (r.ok ? r.json() : null))
          .catch(() => null);
      }
      const win = window.open(url, '_blank', 'noopener,noreferrer');
      return { opened: Boolean(win), blockedByPopup: !win, url, lines, receptionPromise };
    },
  };
}

export function buildPrefilledBookingPageUrl(draft = {}) {
  const params = new URLSearchParams();
  // STRICT PRIVACY: ONLY non-sensitive logistics (clinic, date, time) in URL query string.
  // NEVER place medical concerns, names, phone numbers, or notes in URLs!
  if (draft.clinic) params.set('clinic', draft.clinic);
  if (draft.date && /^\d{4}-\d{2}-\d{2}$/.test(draft.date)) params.set('date', draft.date);
  if (draft.time) {
    const low = draft.time.toLowerCase();
    if (/morning|1[01]:|10\s*am|11\s*am/.test(low)) params.set('time', 'Morning');
    else if (/afternoon|12:|1:|2:|3:|12\s*pm|1\s*pm|2\s*pm/.test(low)) params.set('time', 'Afternoon');
    else if (/evening|6:|7:|8:|6\s*pm|7\s*pm/.test(low)) params.set('time', 'Evening');
    else params.set('time', 'Any available time');
  }
  const qs = params.toString();
  return qs ? `/book-appointment/?${qs}` : '/book-appointment/';
}

// ---------------------------------------------------------------------------
// Deterministic Booking State Machine
// ---------------------------------------------------------------------------

const BOOKING_START_RE =
  /(?:\b(?:book\s+(?:me\s+)?(?:an?\s+)?(?:appointment|consultation|visit|slot)|book\s+(?:at|in|for)\s+(?:karan\s*nagar|paloura(?:\s+chowk)?|amphalla|clinic|branch)|schedule\s+(?:an?\s+)?(?:appointment|consultation|visit|slot)|reserve\s+(?:an?\s+)?(?:appointment|slot)|make\s+(?:an?\s+)?appointment|request\s+(?:an?\s+)?(?:appointment|consultation|slot)|prepare\s+(?:an?\s+|my\s+|the\s+|that\s+)?(?:appointment|booking|consultation|slot|message|request)|(?:appointment|slot)\s+(?:book|at|in|for|tomorrow|today|next|for\s+me|in\s+paloura|at\s+karan|at\s+\d|please|chaidi|chahidi|chahiye|chahida|karun|karna|lena|chhu|chhi)|(?:need|want|would\s+like)\s+(?:an?\s+)?(?:appointment|consultation|visit|slot|to\s+see\s+(?:the\s+)?(?:doctor|dr\.?\s*cheena|dermatologist))|(?:dr\.?|doctor)\s*(?:cheena|langer)?\s*(?:di|da|se|nal|naal|kanne|kannai|nish|seth)?\s*(?:appointment|milna|mulaqat|visit|checkup|slot)|set\s+up\s+(?:an?\s+)?appointment|(?:i\s+)?(?:want|would\s+like)\s+to\s+(?:come|visit)\s+(?:tomorrow|today|day\s+after|next|on\s+\w+|this\s+\w+|at\s+\d|in\s+the\s+(?:morning|afternoon|evening))|(?:when\s+(?:can\s+i\s+see|is)\s+(?:the\s+)?(?:doctor|dr\.?\s*cheena)(?:\s+available)?)|(?:number\s+lana|kado\s+aana|kado\s+mil\s+sakde|mulaqat\s+karun|doctor\s+nish\s+gasun|checkup\s+karwana|dikhaana\s+hai|dikhana\s+hai|book\s+it|book\s+there))\b|अपॉइंटमेंट\s*(?:बुक|लेना|बनाओ|तैयार|चाहिदा|चाहिदी|चाहिए)|डॉक्टर\s*(?:चीना\s*)?(?:कन्नै|से)\s*मिलना|नंबर\s*लाना|ملاقات|اپائنٹمنٹ|ڈاکٹر\s*(?:صٲبس|چینا)?\s*نِش\s*گژھُن)/i;

const PREPARE_CONTINUE_RE =
  /\b(prepare\s+(that|the|my|this)?\s*(appointment\s+)?(message|request|draft)(\s+for\s+me)?|continue\s+(my\s+|the\s+)?(booking|appointment|request|draft)|resume\s+(my\s+|the\s+)?(booking|appointment|draft)|draft\s+(that|the|my)\s*(message|request)|write\s+(that|the|my)\s*(whatsapp\s+)?message)\b/i;

const EDIT_BOOKING_RE =
  /\b(make\s+it\s+\d|change\s+(the\s+|it\s+)?(to\s+|branch|clinic|date|time|slot|concern)|switch\s+(to\s+)?(paloura|karan\s*nagar)|would\s+be\s+better|instead\b|move\s+it\s+to|actually[\s,]+change|update\s+(my\s+)?(appointment|request|booking|time|date|branch))\b/i;

const READ_BOOKING_RE =
  /\b(read\s+(my\s+|the\s+)?(appointment|booking)\s*(request|summary|message|details)?(\s+aloud)?|what'?s\s+in\s+my\s+(appointment|request|draft)|show\s+(me\s+)?(what\s+you(?:'re|\s+are)\s+sending|the\s+message|my\s+(appointment\s+)?(message|request|preview))|preview\s+(the\s+|my\s+)?(whatsapp\s+)?message)\b/i;

const CANCEL_BOOKING_RE =
  /\b(cancel\s+(my\s+|the\s+)?(appointment|booking|request|draft)|start\s+over\s+(booking|appointment)|never\s*mind|discard\s+(the\s+)?(request|draft)|stop\s+booking)\b/i;

const SEND_WHATSAPP_RE =
  /\b(send\s+(it|the\s+message|my\s+request)(\s+for\s+me)?(\s+on\s+whatsapp)?|open\s+whatsapp(\s+now)?|continue\s+to\s+whatsapp|confirm\s+and\s+open\s+whatsapp|yes[,\s]+(send|open)\s+(it|whatsapp))\b/i;

const SESSION_DRAFT_KEY = 'aastha_dew_draft_logistics_v1';

export function createBookingStateMachine({ onAnalytics = () => {} } = {}) {
  let state = 'idle'; // 'idle' | 'collecting' | 'review'
  let draft = createEmptyDraft();
  let lastScheduleCheck = { status: 'ok', message: '', suggestedOptions: [] };
  let lastCmsClinics = null;
  let wasStartedTracked = false;
  let wasCompletedTracked = false;
  let deliveryStatus = 'prepared_draft'; // 'prepared_draft' | 'submitted_request' | 'received_request' | 'doctor_reviewed'
  let deliveryReferenceCode = '';
  let doctorHandoffStatus = 'none'; // 'none' | 'received_request' | 'doctor_reviewed'

  // Restore strictly non-PII, non-medical logistics (clinic, date, time) across same-tab navigation
  try {
    const saved = typeof sessionStorage !== 'undefined' ? sessionStorage.getItem(SESSION_DRAFT_KEY) : null;
    if (saved) {
      const parsed = JSON.parse(saved);
      if (parsed && typeof parsed === 'object' && (parsed.clinic || parsed.date || parsed.time)) {
        state = 'collecting';
        draft.clinic = String(parsed.clinic || '');
        draft.date = String(parsed.date || '');
        draft.time = String(parsed.time || '');
        if (draft.time) {
          const pt = parseTimeExpression(draft.time);
          draft.timeMinutes = pt ? pt.minutes : null;
          lastScheduleCheck = validateSchedule(draft.clinic, pt, lastCmsClinics);
        }
      }
    }
  } catch (_) {}

  function persistLogisticsOnly() {
    try {
      if (typeof sessionStorage === 'undefined') return;
      if (state === 'idle' || (!draft.clinic && !draft.date && !draft.time)) {
        sessionStorage.removeItem(SESSION_DRAFT_KEY);
      } else {
        // STRICT PRIVACY: never write name, mobile, concern, or notes to sessionStorage!
        sessionStorage.setItem(
          SESSION_DRAFT_KEY,
          JSON.stringify({ clinic: draft.clinic, date: draft.date, time: draft.time })
        );
      }
    } catch (_) {}
  }

  let savedDrafts = [];
  let pendingPatientSwitch = null;

  function createEmptyDraft(patientRelation = 'myself') {
    return {
      patientRelation,
      name: '',
      mobile: '',
      clinic: '',
      date: '',
      time: '',
      timeMinutes: null,
      concern: '',
      additionalConcerns: [],
      message: '',
      consent: false,
      consultationSummary: {
        primaryReason: '',
        additionalConcerns: [],
        symptomsAndDuration: '',
        priorTreatments: '',
        questionsForDoctor: '',
        sensitiveNote: '', // RAM-only; NEVER persisted to sessionStorage or auto-added to WhatsApp!
        includeSummaryInWhatsApp: false,
        sensitiveClinicalConsent: false,
      },
    };
  }

  function hasActiveDraft() {
    return state !== 'idle';
  }

  function allConcernsForDraft(d = draft) {
    const list = [];
    const primary = String(d.concern || d.consultationSummary?.primaryReason || '').trim();
    if (primary) list.push(primary);
    for (const c of d.additionalConcerns || []) {
      const clean = String(c || '').trim();
      if (clean && !list.some(x => x.toLowerCase() === clean.toLowerCase())) list.push(clean);
    }
    for (const c of d.consultationSummary?.additionalConcerns || []) {
      const clean = String(c || '').trim();
      if (clean && !list.some(x => x.toLowerCase() === clean.toLowerCase())) list.push(clean);
    }
    return list;
  }

  function buildApprovedSummaryText(summary = draft.consultationSummary) {
    if (!summary || !summary.includeSummaryInWhatsApp) return '';
    const bits = [];
    const concerns = allConcernsForDraft(draft);
    if (concerns.length > 1) bits.push(`Consultation concerns (same patient): ${concerns.join('; ')}`);
    else if (summary.primaryReason) bits.push(`Primary reason: ${summary.primaryReason}`);
    if (summary.symptomsAndDuration) bits.push(`Symptoms/duration: ${summary.symptomsAndDuration}`);
    if (summary.priorTreatments) bits.push(`Previously tried: ${summary.priorTreatments}`);
    if (summary.questionsForDoctor) bits.push(`Questions for Dr. Langer: ${summary.questionsForDoctor}`);
    // STRICT PRIVACY: sensitiveNote is NEVER auto-included in WhatsApp or general form message!
    return bits.join(' | ');
  }

  function getSnapshot() {
    const core = getSharedAppointmentCore();
    const summaryObj = draft.consultationSummary || createEmptyDraft().consultationSummary;
    const concernsList = allConcernsForDraft(draft);
    const relationLabel = relationIdToLabel(draft.patientRelation || 'myself');
    const approvedSummaryMsg = buildApprovedSummaryText(summaryObj);
    const patientPrefix =
      draft.patientRelation && draft.patientRelation !== 'myself'
        ? `Intended patient: ${relationLabel} (requested on their behalf)`
        : '';
    const multiConcernNote =
      concernsList.length > 1
        ? `Additional consultation concerns: ${concernsList.slice(1).join(', ')} (consultation request only — suitability & scheduling decided by Dr. Cheena Langer in person)`
        : '';
    const effectiveDraft = {
      ...draft,
      patientRelation: draft.patientRelation || 'myself',
      patientRelationLabel: relationLabel,
      concern: concernsList[0] || '',
      concerns: concernsList,
      additionalConcerns: concernsList.slice(1),
      message: [patientPrefix, multiConcernNote, draft.message, approvedSummaryMsg].filter(Boolean).join('\n'),
      consultationSummary: { ...summaryObj, additionalConcerns: concernsList.slice(1) },
    };
    const check = core.validateDraft({ ...effectiveDraft, requireConsent: false });
    const scheduleOk = lastScheduleCheck.status === 'ok';
    const readyForWhatsApp = check.valid && scheduleOk;
    return {
      state,
      draft: effectiveDraft,
      patientRelation: effectiveDraft.patientRelation,
      patientRelationLabel: relationLabel,
      savedDraftsCount: savedDrafts.length,
      pendingPatientSwitch: pendingPatientSwitch ? { ...pendingPatientSwitch } : null,
      consultationSummary: { ...summaryObj, additionalConcerns: concernsList.slice(1) },
      hasSummaryContent: Boolean(
        summaryObj.primaryReason ||
          concernsList.length > 1 ||
          summaryObj.symptomsAndDuration ||
          summaryObj.priorTreatments ||
          summaryObj.questionsForDoctor ||
          summaryObj.sensitiveNote
      ),
      hasSensitiveNote: Boolean(summaryObj.sensitiveNote && summaryObj.sensitiveNote.trim()),
      deliveryStatus,
      deliveryStatusLabel: DELIVERY_STATUS_LABELS[deliveryStatus] || DELIVERY_STATUS_LABELS.prepared_draft,
      deliveryReferenceCode,
      doctorHandoffStatus,
      branchTimeOptions: getBranchTimeOptions(draft.clinic, lastCmsClinics),
      readableDate: formatReadableDateIST(draft.date),
      scheduleCheck: { ...lastScheduleCheck },
      validation: check,
      readyForWhatsApp,
      previewLines: core.buildMessageLines(effectiveDraft),
      whatsappUrl: readyForWhatsApp ? core.buildWhatsAppUrl({ ...effectiveDraft, consent: true }) : '',
      prefilledFormUrl: buildPrefilledBookingPageUrl(effectiveDraft),
    };
  }

  function updateField(patch = {}) {
    const prevReady = getSnapshot().readyForWhatsApp;
    const { consultationSummary: sumPatch, ...rest } = patch;
    Object.assign(draft, rest);
    if (rest.concern && !draft.consultationSummary.primaryReason) {
      draft.consultationSummary.primaryReason = rest.concern;
    }
    if (sumPatch && typeof sumPatch === 'object') {
      Object.assign(draft.consultationSummary, sumPatch);
      if (sumPatch.primaryReason !== undefined && !draft.concern) {
        draft.concern = sumPatch.primaryReason;
      }
    }
    if (rest.clinic !== undefined) {
      // Re-validate time against newly selected branch's CMS schedule
      const allowedOpts = getBranchTimeOptions(draft.clinic, lastCmsClinics);
      if (draft.time && draft.time !== 'Any available time' && !allowedOpts.includes(draft.time)) {
        const parsed = parseTimeExpression(draft.time);
        lastScheduleCheck = validateSchedule(draft.clinic, parsed, lastCmsClinics);
        if (lastScheduleCheck.status !== 'ok') {
          draft.time = '';
          draft.timeMinutes = null;
          lastScheduleCheck = { status: 'ok', message: '', suggestedOptions: [] };
        }
      } else if (draft.time) {
        const parsed = parseTimeExpression(draft.time);
        lastScheduleCheck = validateSchedule(draft.clinic, parsed, lastCmsClinics);
      }
    } else if (rest.time !== undefined) {
      const parsed = parseTimeExpression(rest.time);
      draft.timeMinutes = parsed ? parsed.minutes : null;
      lastScheduleCheck = validateSchedule(draft.clinic, parsed, lastCmsClinics);
    }
    if (state === 'idle' && (draft.clinic || draft.date || draft.time || draft.name || draft.mobile)) {
      state = 'collecting';
    }
    deliveryStatus = 'prepared_draft';
    persistLogisticsOnly();
    const snap = getSnapshot();
    if (snap.readyForWhatsApp) {
      state = 'review';
      if (!prevReady && !wasCompletedTracked) {
        wasCompletedTracked = true;
        onAnalytics('dew_appointment_draft_completed', {
          clinic_branch: draft.clinic,
          has_preferred_date: Boolean(draft.date),
          has_preferred_time: Boolean(draft.time && draft.time !== 'Any available time'),
        });
      }
    }
    return snap;
  }

  function updateSummaryField(patch = {}) {
    return updateField({ consultationSummary: patch });
  }

  function clearSummaryField(fieldName) {
    const allowed = ['primaryReason', 'symptomsAndDuration', 'priorTreatments', 'questionsForDoctor', 'sensitiveNote'];
    if (!allowed.includes(fieldName)) return getSnapshot();
    const patch = { [fieldName]: '' };
    if (fieldName === 'sensitiveNote') patch.sensitiveClinicalConsent = false;
    return updateSummaryField(patch);
  }

  function addConsultationConcern(newConcern) {
    const clean = String(newConcern || '').trim();
    if (!clean) return getSnapshot();
    const existing = allConcernsForDraft(draft);
    if (!existing.length) {
      draft.concern = clean;
      draft.consultationSummary.primaryReason = clean;
    } else if (!existing.some(x => x.toLowerCase() === clean.toLowerCase())) {
      draft.additionalConcerns = [...(draft.additionalConcerns || []), clean];
      draft.consultationSummary.additionalConcerns = [...draft.additionalConcerns];
    }
    if (state === 'idle') state = 'collecting';
    deliveryStatus = 'prepared_draft';
    return getSnapshot();
  }

  function removeConsultationConcern(targetConcern) {
    const clean = String(targetConcern || '').trim().toLowerCase();
    draft.additionalConcerns = (draft.additionalConcerns || []).filter(c => String(c).toLowerCase() !== clean);
    draft.consultationSummary.additionalConcerns = [...draft.additionalConcerns];
    deliveryStatus = 'prepared_draft';
    return getSnapshot();
  }

  function switchPatientDraft(nextRelation, { mode = 'separate', newConcern = '', carryClinic = true } = {}) {
    const prevClinic = carryClinic ? draft.clinic : '';
    if (mode === 'separate' && hasActiveDraft()) {
      // Preserve prior patient's draft separately — NEVER leak concerns, name, or mobile to new patient!
      savedDrafts.push(JSON.parse(JSON.stringify(draft)));
    }
    // Start a completely isolated blank draft for the intended patient (ZERO cross-patient bleed!)
    draft = createEmptyDraft(nextRelation || 'myself');
    if (prevClinic) draft.clinic = prevClinic;
    if (newConcern) {
      draft.concern = newConcern;
      draft.consultationSummary.primaryReason = newConcern;
    }
    state = 'collecting';
    lastScheduleCheck = { status: 'ok', message: '', suggestedOptions: [] };
    deliveryStatus = 'prepared_draft';
    deliveryReferenceCode = '';
    doctorHandoffStatus = 'none';
    pendingPatientSwitch = null;
    persistLogisticsOnly();
    return getSnapshot();
  }

  function clearEntireSummary() {
    draft.consultationSummary = createEmptyDraft(draft.patientRelation || 'myself').consultationSummary;
    draft.additionalConcerns = [];
    deliveryStatus = 'prepared_draft';
    return getSnapshot();
  }

  function mergeConsultationContext(ctx = {}) {
    if (!ctx || typeof ctx !== 'object') return;
    const s = draft.consultationSummary;
    if (ctx.primaryReason && !s.primaryReason) {
      s.primaryReason = String(ctx.primaryReason).slice(0, 200);
      if (!draft.concern) draft.concern = s.primaryReason;
    }
    if (ctx.symptomsAndDuration) {
      s.symptomsAndDuration = s.symptomsAndDuration
        ? `${s.symptomsAndDuration}; ${ctx.symptomsAndDuration}`.slice(0, 420)
        : String(ctx.symptomsAndDuration).slice(0, 420);
    }
    if (ctx.priorTreatments) {
      s.priorTreatments = s.priorTreatments
        ? `${s.priorTreatments}; ${ctx.priorTreatments}`.slice(0, 320)
        : String(ctx.priorTreatments).slice(0, 320);
    }
    if (ctx.questionsForDoctor) {
      s.questionsForDoctor = s.questionsForDoctor
        ? `${s.questionsForDoctor}; ${ctx.questionsForDoctor}`.slice(0, 320)
        : String(ctx.questionsForDoctor).slice(0, 320);
    }
    if (ctx.sensitiveNote) {
      s.sensitiveNote = s.sensitiveNote
        ? `${s.sensitiveNote}; ${ctx.sensitiveNote}`.slice(0, 420)
        : String(ctx.sensitiveNote).slice(0, 420);
    }
  }

  function markDeliveryStatus(nextStatus, { referenceCode = '', doctorHandoff = '' } = {}) {
    if (DELIVERY_STATUS_LABELS[nextStatus]) {
      deliveryStatus = nextStatus;
    }
    if (referenceCode) deliveryReferenceCode = referenceCode;
    if (doctorHandoff) doctorHandoffStatus = doctorHandoff;
    return getSnapshot();
  }

  function cancel() {
    state = 'idle';
    draft = createEmptyDraft();
    lastScheduleCheck = { status: 'ok', message: '', suggestedOptions: [] };
    wasStartedTracked = false;
    wasCompletedTracked = false;
    deliveryStatus = 'prepared_draft';
    deliveryReferenceCode = '';
    doctorHandoffStatus = 'none';
    persistLogisticsOnly();
  }

  function startFromContext({ concern = '', clinic = '', inputMode = 'chat' } = {}) {
    if (state === 'idle') {
      state = 'collecting';
      if (concern && !draft.concern) draft.concern = concern;
      if (clinic && !draft.clinic) draft.clinic = clinic;
      if (!wasStartedTracked) {
        wasStartedTracked = true;
        onAnalytics('dew_appointment_draft_started', {
          clinic_branch: draft.clinic || 'not_selected',
          input_mode: inputMode,
        });
      }
    }
    return getSnapshot();
  }

  function buildMissingSummary() {
    const missing = [];
    if (!draft.clinic) missing.push('preferred Jammu branch (Karan Nagar or Paloura Chowk)');
    if (lastScheduleCheck.status !== 'ok') missing.push('a time within published consultation hours');
    else if (!draft.time) missing.push('preferred timing');
    if (!draft.name) missing.push('your full name');
    if (!/^\d{10}$/.test(String(draft.mobile || '').replace(/\D/g, ''))) missing.push('your 10-digit mobile number');
    return missing;
  }

  /**
   * Processes a user utterance against the deterministic local booking state machine.
   * Returns a full Derma Dew response object if handled by the booking workflow,
   * OR returns `null` if the visitor asked an unrelated question (preserving the draft!).
   */
  function handleUtterance(rawText, { lang = 'en-IN', inputMode = 'chat', fromVoice = false, nowDate = new Date(), cmsClinics = null, carriedClinic = '', forceBooking = false } = {}) {
    if (Array.isArray(cmsClinics) && cmsClinics.length) lastCmsClinics = cmsClinics;
    const raw = String(rawText || '').trim();
    if (!raw) return null;
    const text = normaliseOrchestrationText(raw);
    const isHi = lang === 'hi-IN' || /[\u0900-\u097F]/.test(text);

    // 0a. Resolve pending separate-vs-replace patient disambiguation cleanly!
    if (pendingPatientSwitch) {
      const wantsSeparate = /\b(separate|new\s+(?:appointment|request)|another\s+(?:appointment|request)|keep\s+both|both)\b/i.test(text);
      const wantsReplace = /\b(replace|modify|change\s+(?:the\s+)?(?:current|existing)|overwrite|instead|just\s+for)\b/i.test(text);
      if (wantsSeparate || wantsReplace) {
        const { targetRelation, newConcern } = pendingPatientSwitch;
        const mode = wantsSeparate ? 'separate' : 'replace';
        const snap = switchPatientDraft(targetRelation, { mode, newConcern, carryClinic: true });
        const relLabel = relationIdToLabel(targetRelation);
        return {
          mood: 'happy',
          lang: isHi ? 'hi-IN' : 'en-IN',
          localBookingOnly: true,
          text:
            mode === 'separate'
              ? `Done — I've kept the previous appointment request separate (${savedDrafts.length} saved) and started a fresh, isolated consultation request for ${relLabel.toLowerCase()} with none of the previous patient's medical details copied over. Please add ${relLabel.toLowerCase()}'s details below (reception confirms every slot).`
              : `Done — I've switched this appointment request to ${relLabel.toLowerCase()} and cleared the previous patient's medical concerns and contact details so nothing mixes between patients. Please review and complete the fields below.`,
          appointmentCard: { ...snap, editing: true },
        };
      }
    }

    // 0b. Explicit "Add <concern> to this appointment / consultation summary" for the SAME patient!
    const addConcernMatch = text.match(/\b(?:add|include|also\s+(?:have|mention|add)|and\s+also)\s+([^.!?\n]{2,80})/i);
    if (hasActiveDraft() && addConcernMatch && !extractPatientRelationship(text)) {
      const addedConcern = extractConcern(addConcernMatch[1] || text);
      const existingConcerns = allConcernsForDraft(draft);
      if (addedConcern && existingConcerns.length >= 1 && !existingConcerns.some(c => c.toLowerCase() === addedConcern.toLowerCase())) {
        const snap = addConsultationConcern(addedConcern);
        return {
          mood: 'happy',
          lang: isHi ? 'hi-IN' : 'en-IN',
          localBookingOnly: true,
          text:
            `Added "${addedConcern}" as a separate concern alongside "${existingConcerns[0]}" in this single consultation request for ${relationIdToLabel(draft.patientRelation).toLowerCase()}. ` +
            `Note: This is a consultation request (not a confirmed procedure session) — Dr. Cheena Langer decides suitability and whether multiple treatments can be performed together during your in-person assessment.`,
          appointmentCard: { ...snap, editing: true, showSummaryEditor: true },
        };
      }
    }

    // 0c. Patient Identity & Multiple Appointments Guard:
    //     NEVER silently transfer one patient's concerns, identity, contact details, or preferences to another!
    const relInfo = extractPatientRelationship(text);
    const parsedConcernForRel = extractConcern(text);
    if (relInfo) {
      const currentRel = draft.patientRelation || 'myself';
      if (hasActiveDraft() && relInfo.relation !== currentRel) {
        pendingPatientSwitch = {
          targetRelation: relInfo.relation,
          newConcern: parsedConcernForRel || '',
        };
        const curLabel = relationIdToLabel(currentRel).toLowerCase();
        const nextLabel = relationIdToLabel(relInfo.relation).toLowerCase();
        return {
          mood: 'curious',
          lang: isHi ? 'hi-IN' : 'en-IN',
          localBookingOnly: true,
          text:
            `You currently have an open consultation request draft for ${curLabel}. ` +
            `To keep each patient's medical concerns, name, and contact details strictly separate, would you like to create a separate appointment request for ${nextLabel}, or replace/modify the current request (clearing ${curLabel}'s details)?`,
          followUps: [
            { label: `Create separate request for ${nextLabel}`, query: `Create a separate appointment request for ${nextLabel}` },
            { label: `Replace current request for ${nextLabel}`, query: `Replace the current appointment request for ${nextLabel}` },
          ],
        };
      }
      if (!hasActiveDraft()) {
        // Fresh draft directly for intended patient!
        draft = createEmptyDraft(relInfo.relation);
        if (parsedConcernForRel) {
          draft.concern = parsedConcernForRel;
          draft.consultationSummary.primaryReason = parsedConcernForRel;
        }
        state = 'collecting';
      }
    }

    // 1. Cancel active request
    if (hasActiveDraft() && CANCEL_BOOKING_RE.test(text)) {
      cancel();
      return {
        mood: 'acknowledge',
        lang: isHi ? 'hi-IN' : 'en-IN',
        localBookingOnly: true,
        text: isHi
          ? 'ठीक है, मैंने आपका अपॉइंटमेंट अनुरोध ड्राफ्ट रद्द कर दिया है। अगर बाद में फिर से तैयार करना हो तो बस बताइए!'
          : "No problem — I've cancelled your appointment request draft. Just let me know whenever you'd like to prepare one again!",
        followUps: [
          { label: 'Jammu clinic timings', intent: 'clinics' },
          { label: 'Browse skin concerns', intent: 'concerns' },
        ],
      };
    }

    // 2. Read current appointment request aloud
    if (hasActiveDraft() && READ_BOOKING_RE.test(text)) {
      const snap = getSnapshot();
      const d = snap.draft;
      const summary = [
        `Here is your current appointment request draft for Aastha Skin Centre (not yet confirmed):`,
        d.name ? `Name: ${d.name}.` : 'Name: not entered yet.',
        d.mobile ? `Mobile: ${d.mobile}.` : 'Mobile number: not entered yet.',
        d.clinic ? `Clinic branch: ${d.clinic}.` : 'Clinic branch: not chosen yet.',
        d.date ? `Preferred date: ${formatReadableDateIST(d.date)}.` : 'Preferred date: not chosen yet.',
        d.time ? `Preferred time: ${d.time}.` : 'Preferred time: any available time.',
        d.concern ? `Reason: ${d.concern}.` : '',
        'Reception confirms every appointment after you send the message in WhatsApp.',
      ].filter(Boolean).join(' ');
      return {
        mood: 'acknowledge',
        lang: 'en-IN',
        localBookingOnly: true,
        speakAgain: true,
        text: summary,
        appointmentCard: snap,
      };
    }

    // 3. Explicit WhatsApp handoff ("Send it for me" / "Continue to WhatsApp")
    if (hasActiveDraft() && SEND_WHATSAPP_RE.test(text)) {
      const snap = getSnapshot();
      if (!snap.readyForWhatsApp) {
        const missing = buildMissingSummary();
        return {
          mood: 'curious',
          lang: isHi ? 'hi-IN' : 'en-IN',
          localBookingOnly: true,
          text:
            `Before opening WhatsApp, we just need ${missing.join(' and ')}. ` +
            `You can fill or edit them directly in the card below — everything stays private on your device and is never sent to cloud AI.`,
          appointmentCard: { ...snap, editing: true },
        };
      }
      return {
        mood: 'celebrate',
        lang: isHi ? 'hi-IN' : 'en-IN',
        localBookingOnly: true,
        text:
          "Your appointment request message is ready! Please tap “Continue to WhatsApp” below to open Aastha's official WhatsApp chat, review the prefilled message, and tap Send in WhatsApp. Opening WhatsApp does not automatically send the message — reception will confirm your branch, date, and time once you send it.",
        appointmentCard: { ...snap, highlightWhatsApp: true, attemptOpenWhatsApp: !fromVoice },
      };
    }

    // 4. Detect whether this message starts, continues, or edits a booking draft
    const isStart = BOOKING_START_RE.test(text);
    const isPrepareContinue = PREPARE_CONTINUE_RE.test(text);
    const isEdit = hasActiveDraft() && EDIT_BOOKING_RE.test(text);

    // Detect inline answers while collecting (e.g., user replies "Paloura at 6:30 PM", "Aarav Sharma 9876543210", "tomorrow", "make it 6 PM")
    const parsedDate = parseRelativeDateIST(text, nowDate);
    const parsedTime = parseTimeExpression(text);
    const parsedBranch = extractBranch(text);
    const parsedConcern = extractConcern(text);
    const parsedPersonal = extractPersonalFieldsFromBookingReply(text);

    const looksLikeBookingSlotReply =
      hasActiveDraft() &&
      !isStart &&
      !/\b(capital|muslim|christian|hindu|christmas|diwali|holi|joke|weather|hurt|pain|bleed|diagnos|prescrib|fee|cost|500|follow[\s-]?up|dr\.?\s*cheena|publication|journal|scroll|pause|bigger)\b/i.test(text) &&
      (Boolean(parsedDate) || Boolean(parsedTime) || Boolean(parsedBranch) || Boolean(parsedPersonal.name) || Boolean(parsedPersonal.mobile));

    if (!forceBooking && !isStart && !isPrepareContinue && !isEdit && !looksLikeBookingSlotReply) {
      // Unrelated question — DO NOT consume it; preserve existing draft for later!
      return null;
    }

    // Transition into booking workflow
    if (state === 'idle') {
      state = 'collecting';
      if (!wasStartedTracked) {
        wasStartedTracked = true;
        onAnalytics('dew_appointment_draft_started', {
          clinic_branch: parsedBranch || carriedClinic || draft.clinic || 'not_selected',
          input_mode: fromVoice ? 'voice' : inputMode,
        });
      }
    }

    // Merge ONLY newly supplied fields (and carry over selected clinic from routing if not yet set!)
    if (parsedBranch) draft.clinic = parsedBranch;
    else if (!draft.clinic && carriedClinic) draft.clinic = carriedClinic;
    if (parsedDate) draft.date = parsedDate.isoDate;
    if (parsedConcern) {
      if (!draft.concern) {
        draft.concern = parsedConcern;
        if (!draft.consultationSummary.primaryReason) draft.consultationSummary.primaryReason = parsedConcern;
      } else if (draft.concern.toLowerCase() !== parsedConcern.toLowerCase()) {
        addConsultationConcern(parsedConcern);
      }
    }
    if (parsedPersonal.name) draft.name = parsedPersonal.name;
    if (parsedPersonal.mobile) draft.mobile = parsedPersonal.mobile;

    if (parsedTime) {
      draft.time = parsedTime.display;
      draft.timeMinutes = parsedTime.minutes;
      lastScheduleCheck = validateSchedule(draft.clinic, parsedTime, lastCmsClinics);
      // If branch wasn't specified and time uniquely matches one doctor's window, suggest it cleanly
      if (!draft.clinic && lastScheduleCheck.status === 'ok' && lastScheduleCheck.inferredBranch) {
        draft.clinic = lastScheduleCheck.inferredBranch;
      }
    } else if (parsedBranch && draft.time) {
      const existingTime = parseTimeExpression(draft.time);
      lastScheduleCheck = validateSchedule(draft.clinic, existingTime, lastCmsClinics);
    }
    persistLogisticsOnly();

    const snap = getSnapshot();

    if (snap.readyForWhatsApp) {
      state = 'review';
      if (!wasCompletedTracked) {
        wasCompletedTracked = true;
        onAnalytics('dew_appointment_draft_completed', {
          clinic_branch: draft.clinic,
          has_preferred_date: Boolean(draft.date),
          has_preferred_time: Boolean(draft.time && draft.time !== 'Any available time'),
        });
      }
      return {
        mood: 'celebrate',
        lang: isHi ? 'hi-IN' : 'en-IN',
        localBookingOnly: true,
        text: isHi
          ? `आपका अपॉइंटमेंट अनुरोध तैयार है (${draft.clinic}${snap.readableDate ? `, ${snap.readableDate}` : ''}${draft.time ? `, ${draft.time}` : ''})। कृपया नीचे समीक्षा करें और WhatsApp पर भेजने के लिए “Continue to WhatsApp” दबाएँ — रिसेप्शन समय की पुष्टि करेगा।`
          : `Your appointment request draft is ready for ${draft.clinic}${snap.readableDate ? ` on ${snap.readableDate}` : ''}${draft.time ? ` at ${draft.time}` : ''}! Please review the card below (you can edit anything or say “make it 6 PM instead”), then tap “Continue to WhatsApp” to review and send it to reception.`,
        appointmentCard: snap,
        followUps: [
          { label: 'Read my appointment request', query: 'read my appointment request' },
          { label: 'Cancel request', query: 'cancel my appointment request' },
        ],
      };
    }

    // Schedule conflict (e.g. "tomorrow at 7 AM" or "7 PM at Karan Nagar")
    if (lastScheduleCheck.status !== 'ok') {
      const keptBits = [];
      if (snap.readableDate) keptBits.push(`Date noted: ${snap.readableDate}`);
      if (draft.clinic) keptBits.push(`Branch: ${draft.clinic}`);
      const keptPrefix = keptBits.length ? `I've saved what you shared (${keptBits.join(' · ')}). ` : '';
      const msg = isPrepareContinue
        ? `I'd love to prepare your WhatsApp appointment request${snap.readableDate ? ` for ${snap.readableDate}` : ''}! Since ${lastScheduleCheck.timeLabel || draft.time} is outside Dr. Cheena Langer's published consultation slots, please choose one of the published timings below (Karan Nagar 11:00 AM–3:00 PM or Paloura Chowk 6:00 PM–8:00 PM) and add your name and 10-digit mobile number in the card below — reception will confirm availability once you send it.`
        : `${keptPrefix}${lastScheduleCheck.message}`;
      return {
        mood: 'curious',
        lang: isHi ? 'hi-IN' : 'en-IN',
        localBookingOnly: true,
        text: msg,
        appointmentCard: { ...snap, editing: true },
        followUps: (lastScheduleCheck.suggestedOptions || []).map(opt => ({
          label: opt.label,
          query: `Change branch to ${opt.branch} and make it ${opt.time}`,
        })),
      };
    }

    // Valid partial draft — ask ONLY for missing required fields!
    const capturedBits = [];
    if (draft.clinic) capturedBits.push(draft.clinic);
    if (snap.readableDate) capturedBits.push(snap.readableDate);
    if (draft.time) capturedBits.push(draft.time);
    if (draft.concern) capturedBits.push(draft.concern);
    if (draft.name) capturedBits.push(`Name: ${draft.name}`);
    if (draft.mobile) capturedBits.push(`Mobile: ${draft.mobile}`);

    const isDoi = lang === 'doi-IN';
    const isKs = lang === 'ks-IN';
    const useLatinRegional = (isDoi || isKs) && !/[\u0900-\u097F\u0600-\u06FF]/.test(text);

    const missing = buildMissingSummary();
    let intro = '';
    let askLine = '';
    if (isDoi) {
      intro = useLatinRegional
        ? capturedBits.length
          ? `Main Dr. Cheena Langer di appointment request shuru kari ditti ae (${capturedBits.join(' · ')}).`
          : 'Zaroor ji! Main Dr. Cheena Langer di appointment request card thalle kholi ditta ae.'
        : capturedBits.length
          ? `मैं डॉ. चीना लांगर दी अपॉइंटमेंट रिक्वेस्ट शुरू करी दित्ती ऐ (${capturedBits.join(' · ')})।`
          : 'ज़रूर जी! मैं डॉ. चीना लांगर दी अपॉइंटमेंट रिक्वेस्ट कार्ड थल्ले खोली दित्ता ऐ।';
      askLine = useLatinRegional
        ? ' Thalle ditte card ch apna pasandida Jammu clinic (Karan Nagar 11 AM–3 PM jaan Paloura Chowk 6 PM–8 PM), tareekh, naam te mobile number bharo — tundi jaankari tunde phone te hi safe rehndi ae te reception appointment pakka kareg.'
        : ' थल्ले दित्ते कार्ड च अपना पसंदीदा जम्मू क्लिनिक (करण नगर 11 AM–3 PM जां पलौरा चौक 6 PM–8 PM), तारीख़, नां ते मोबाइल नंबर भरो — तुंदी निजी जानकारी डिवाइस ते ही सुरक्षित रौंह्‌दी ऐ ते रिसेप्शन समय पक्का करग।';
    } else if (isKs) {
      intro = useLatinRegional
        ? capturedBits.length
          ? `Mye Dr. Cheena Langer seth mulaqat request shuru kor (${capturedBits.join(' · ')}).`
          : 'Zaroor! Mye Dr. Cheena Langer seth appointment request card bon kholmut chhu.'
        : capturedBits.length
          ? `میہ ڈاکٹر چینا لانگر سۭتۍ ملاقات درخواست شُروع کٔر (${capturedBits.join(' · ')})۔`
          : 'ضرور! میہ ڈاکٹر چینا لانگر سۭتۍ اپائنٹمنٹ درخواست کارڈ بۄنہٕ کھوٗل۔';
      askLine = useLatinRegional
        ? ' Bon card manz Jammu clinic (Karan Nagar 11 AM–3 PM ya Paloura 6 PM–8 PM), tareekh, naav te mobile bhariv — reception slot confirm kari.'
        : ' بۄنہٕ کارڈ منز جموں کلینک (کرن نگر 11 AM–3 PM یا پلورا 6 PM–8 PM)، تاریخ، ناو تہٕ موبائل بھٔرِو — ریسیپشن وقت پکہٕ کرِ۔';
    } else if (isHi) {
      intro = capturedBits.length
        ? `मैंने डॉ. चीना लांगर के लिए आपका अपॉइंटमेंट अनुरोध शुरू कर दिया है (${capturedBits.join(' · ')})।`
        : 'बिल्कुल! मैंने डॉ. चीना लांगर के लिए नीचे अपॉइंटमेंट अनुरोध कार्ड खोल दिया है।';
      askLine = ' कृपया नीचे अपना पसंदीदा जम्मू क्लिनिक, तारीख़, समय, नाम और 10 अंकों का मोबाइल नंबर भरें — यह जानकारी आपके डिवाइस पर ही सुरक्षित रहती है और रिसेप्शन अपॉइंटमेंट की पुष्टि करता है।';
    } else {
      intro = isPrepareContinue
        ? "I've got your appointment request draft open right here!"
        : capturedBits.length
          ? `I've started your appointment request with ${capturedBits.join(' · ')}.`
          : "I'd be happy to prepare your appointment request for Aastha Skin Centre!";
      askLine = missing.length
        ? ` Please fill in ${missing.join(' and ')} in the card below (or tell me here) — your personal details stay strictly private on your device and are never sent to external AI. Remember, this prepares a request for reception to confirm.`
        : ' Please review the request card below and tap Continue to WhatsApp when ready.';
    }

    const quickChoices = [];
    if (!draft.clinic) {
      quickChoices.push({ label: 'Karan Nagar (11 AM–3 PM)', query: 'Change branch to Karan Nagar' });
      quickChoices.push({ label: 'Paloura Chowk (6 PM–8 PM)', query: 'Change branch to Paloura Chowk' });
    }
    if (!draft.time && draft.clinic === 'Paloura Chowk') {
      quickChoices.push({ label: 'Make it 6:30 PM', query: 'Make it 6:30 PM' });
      quickChoices.push({ label: 'Make it 7:00 PM', query: 'Make it 7:00 PM' });
    } else if (!draft.time && draft.clinic === 'Karan Nagar') {
      quickChoices.push({ label: 'Make it 11:30 AM', query: 'Make it 11:30 AM' });
      quickChoices.push({ label: 'Make it 2:00 PM', query: 'Make it 2:00 PM' });
    }

    return {
      mood: 'happy',
      lang: lang || (isHi ? 'hi-IN' : 'en-IN'),
      localBookingOnly: true,
      text: `${intro}${askLine}`,
      appointmentCard: { ...snap, editing: true },
      followUps: quickChoices.slice(0, 3),
    };
  }

  return {
    getSnapshot,
    hasActiveDraft,
    updateField,
    updateSummaryField,
    clearSummaryField,
    clearEntireSummary,
    addConsultationConcern,
    removeConsultationConcern,
    switchPatientDraft,
    mergeConsultationContext,
    markDeliveryStatus,
    startFromContext,
    cancel,
    handleUtterance,
  };
}
