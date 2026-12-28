/**
 * Sitewide Context-Aware Derma Dew Assistant (Local Deterministic Wagtail CMS Guide)
 *
 * - Uses the existing approved-for-private-review Derma Dew character & SVG face rig.
 * - Deterministic local search over verified published Wagtail CMS data (/__derma-dew/index.json).
 * - Zero paid AI APIs, zero external transmission, zero storage of user queries/notes.
 * - Strict clinical guardrails: never diagnoses, prescribes, assesses suitability, accepts photos,
 *   or confirms appointments; directs clinical questions to published guides & reception/booking.
 */

const CLINICAL_GUARDRAIL_RE = /\b(diagnos\w*|prescrib\w*|medicine|tablet|capsule|antibiotic|steroid|cream\s+(should|can|for\s+my)|ointment\s+for|what\s+should\s+i\s+(use|apply|take)|which\s+(laser|peel|treatment|cream)\s+is\s+best\s+for\s+me|best\s+for\s+my|am\s+i\s+(a\s+candidate|suitable)|suitab\w*|can\s+i\s+send\s+(a\s+)?(photo|pic|image)|upload\s+(photo|pic|image)|confirm\s+(my\s+)?(appointment|slot|booking)|book\s+my\s+slot|is\s+this\s+(cancer|fungal|ringworm|eczema|psoriasis|melasma|vitiligo)|cure\s+my|dosage|side\s+effects?\s+for\s+me)\b/i;

const SYNONYMS = {
  pimple: ['acne', 'papules', 'pustules', 'blackheads', 'whiteheads'],
  pimples: ['acne', 'papules', 'pustules'],
  zit: ['acne'],
  zits: ['acne'],
  breakout: ['acne'],
  breakouts: ['acne'],
  jhaiya: ['melasma', 'pigmentation'],
  spots: ['pigmentation', 'freckles', 'sun damage', 'melasma'],
  marks: ['acne scar', 'post-acne', 'pigmentation'],
  pits: ['acne scar', 'mnrf', 'fractional co2'],
  balding: ['hair fall', 'hair transplant', 'alopecia'],
  thinning: ['hair fall', 'prp', 'gfc'],
  shedding: ['hair fall'],
  dad: ['fungal', 'ringworm'],
  daad: ['fungal', 'ringworm'],
  ringworm: ['fungal'],
  khujli: ['itching', 'eczema', 'scabies', 'allergy', 'fungal'],
  itch: ['itching', 'eczema', 'allergy', 'urticaria', 'scabies'],
  itchy: ['itching', 'eczema', 'dandruff', 'scabies'],
  botox: ['botulinum toxin', 'dermal fillers'],
  filler: ['dermal fillers', 'botulinum toxin'],
  fillers: ['dermal fillers', 'botulinum toxin'],
  wrinkles: ['botulinum toxin', 'hifu', 'rf skin tightening'],
  sagging: ['hifu', 'rf skin tightening'],
  tightening: ['hifu', 'rf skin tightening'],
  ultrasound: ['hifu'],
  facial: ['hydrafacial', 'medifacial', 'chemical peel'],
  glow: ['hydrafacial', 'chemical peel', 'q-switched'],
  child: ['paediatric', 'children'],
  children: ['paediatric'],
  baby: ['paediatric'],
  kid: ['paediatric'],
  kids: ['paediatric'],
  nail: ['ingrown toenail', 'nail surgery'],
  toenail: ['ingrown toenail'],
  foot: ['corn', 'ingrown toenail', 'fungal'],
  fee: ['policy', 'consultation', '500'],
  fees: ['policy', 'consultation', '500'],
  cost: ['policy', 'consultation', '500'],
  charges: ['policy', 'consultation', '500'],
  price: ['policy', 'consultation', '500'],
  followup: ['policy', 'follow-up', '10 days'],
  timings: ['clinic', 'hours', 'karan nagar', 'paloura'],
  timing: ['clinic', 'hours', 'karan nagar', 'paloura'],
  hours: ['clinic', 'karan nagar', 'paloura'],
  open: ['clinic', 'hours'],
  address: ['clinic', 'karan nagar', 'paloura', 'directions'],
  location: ['clinic', 'karan nagar', 'paloura'],
  locations: ['clinic', 'karan nagar', 'paloura'],
  directions: ['clinic', 'karan nagar', 'paloura'],
  map: ['clinic', 'karan nagar', 'paloura'],
  amphalla: ['karan nagar'],
  doctor: ['dr cheena langer', 'physician'],
  dermatologist: ['dr cheena langer', 'physician'],
  cheena: ['dr cheena langer'],
  langer: ['dr cheena langer'],
  publications: ['dr cheena langer', 'selected work'],
  book: ['appointment', 'request', 'whatsapp', 'reception'],
  appointment: ['booking', 'request', 'policy', 'whatsapp'],
  whatsapp: ['booking', 'reception'],
  phone: ['reception', 'call'],
  contact: ['reception', 'call'],
};

const MOODS = {
  idle: [1.2, -0.4, -0.8, 0, 0],
  search: [2.8, -1.6, -2.6, 1.8, 0.4],
  guides: [3.0, -0.3, 2.0, 0.4, 1.8],
  clinics: [2.9, 1.1, 3.2, 1.5, 1.0],
  visit: [1.6, 2.0, -1.4, 1.8, 2.2],
  guardrail: [0.2, 0.8, 0, 1.2, 1.2],
};

function esc(value) {
  return String(value || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

const GROUP_LABELS = {
  acne: 'Acne & scar care',
  pigment: 'Pigmentation & sun care',
  hair: 'Hair & scalp care',
  laser: 'Laser & light dermatology',
  aesthetic: 'Aesthetic dermatology',
  medical: 'Medical dermatology',
};

function cleanSummary(summary, group) {
  const text = String(summary || '').trim();
  if (!text || /^Dermatologist-led assessment and personalised care for /i.test(text)) {
    return GROUP_LABELS[group] || 'Published dermatology guide';
  }
  return text;
}

function getPageChapters() {
  const article = document.querySelector('#published-guide article, main article');
  if (!article) return [];
  return [...article.querySelectorAll('h2[id]')]
    .map(h => ({ title: h.textContent.trim(), anchor: h.id }))
    .filter(item => item.title && item.anchor)
    .slice(0, 8);
}

export function mountDermaDewAssistant(root) {
  const host = root.querySelector('[data-derma-assistant]');
  if (!host || host.dataset.dewMounted) return;
  host.dataset.dewMounted = 'true';

  const openTriggers = [...root.querySelectorAll('[data-dew-open]')];
  const closeBtn = host.querySelector('[data-dew-close]');
  const backdrop = host.querySelector('[data-dew-backdrop]');
  const sheet = host.querySelector('[data-dew-sheet]');
  const portrait = host.querySelector('[data-dew-portrait]');
  const contextLine = host.querySelector('[data-dew-context-line]');
  const form = host.querySelector('[data-dew-form]');
  const input = host.querySelector('[data-dew-input]');
  const clearBtn = host.querySelector('[data-dew-clear]');
  const chipsWrap = host.querySelector('[data-dew-chips]');
  const resultsWrap = host.querySelector('[data-dew-results]');
  const bodyEl = host.querySelector('[data-dew-body]');

  const pageFamily = host.dataset.pageFamily || 'home';
  const pagePath = host.dataset.pagePath || location.pathname;
  const pageTitle = host.dataset.pageTitle || document.title;
  const pageSlug = host.dataset.pageSlug || '';
  const clinicSlug = host.dataset.clinicSlug || '';
  const indexUrl = host.dataset.indexUrl || '/__derma-dew/index.json';
  const liveChapters = getPageChapters();

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const moving = () => !reduced.matches && !root.classList.contains('is-paused');

  let indexData = null;
  let loadingPromise = null;
  let lastTrigger = null;
  let face = null;
  let blinkTimer = 0;
  let activeView = 'context';

  function pose(moodKey = 'idle') {
    if (!portrait) return;
    const [x, y, lean, left, right] = MOODS[moodKey] || MOODS.idle;
    portrait.dataset.guidePose = moodKey;
    portrait.style.setProperty('--guide-x', x + 'px');
    portrait.style.setProperty('--guide-y', y + 'px');
    portrait.style.setProperty('--guide-lean', lean + 'deg');
    if (!face) return;
    face.querySelector('[data-brow-left]')?.setAttribute('d', `M34 50 Q40 ${46 - left} 46 ${49 - left}`);
    face.querySelector('[data-brow-right]')?.setAttribute('d', `M54 ${49 - right} Q60 ${46 - right} 66 50`);
    face.querySelector('[data-mouth]')?.setAttribute(
      'd',
      moodKey === 'visit'
        ? 'M43 67 Q50 70 57 67 Q50 75 43 67Z'
        : 'M43 68 Q50 69.5 57 68 Q50 70.8 43 68Z'
    );
    if (moving()) {
      clearTimeout(blinkTimer);
      portrait.classList.add('is-blinking');
      blinkTimer = setTimeout(() => portrait.classList.remove('is-blinking'), 110);
    }
  }

  function activateRig() {
    if (!portrait || face) return;
    const tpl = host.querySelector('[data-dew-rig]');
    if (!tpl) return;
    face = tpl.content.firstElementChild.cloneNode(true);
    const img = face.querySelector('image');
    if (img) img.addEventListener('load', () => { portrait.dataset.rigReady = ''; }, { once: true });
    portrait.append(face);
    portrait.dataset.rigReady = '';
    pose('idle');
  }

  async function ensureIndex() {
    if (indexData) return indexData;
    if (!loadingPromise) {
      loadingPromise = fetch(indexUrl, { credentials: 'same-origin' })
        .then(r => {
          if (!r.ok) throw new Error('Index unavailable');
          return r.json();
        })
        .then(data => {
          indexData = data;
          return data;
        })
        .catch(() => null);
    }
    return loadingPromise;
  }

  function buildContextConfig() {
    const is404 = document.querySelector('.v4-missing') !== null;
    const isSearch = pagePath.startsWith('/search');
    if (is404) {
      return {
        line: 'Page not found — let me help you reach the right Aastha guide or clinic.',
        chips: [
          { id: 'context', label: 'Find a page' },
          { id: 'concerns', label: 'Patient concerns' },
          { id: 'treatments', label: 'Treatments' },
          { id: 'clinics', label: 'Jammu clinics' },
          { id: 'policy', label: 'Fees & booking' },
        ],
      };
    }
    if (isSearch) {
      return {
        line: 'Instant guide finder across all 52 treatments, 8 concern areas, clinics & journal.',
        chips: [
          { id: 'context', label: 'Browse top topics' },
          { id: 'concerns', label: 'Concerns' },
          { id: 'treatments', label: 'Treatments' },
          { id: 'journal', label: 'Skin journal' },
          { id: 'clinics', label: 'Jammu clinics' },
        ],
      };
    }
    if ((pageFamily === 'treatment' || pageFamily === 'article') && liveChapters.length) {
      return {
        line: `Reading "${pageTitle}" — jump to a chapter or explore related care.`,
        chips: [
          { id: 'context', label: 'On this page' },
          { id: 'related', label: 'Related guides' },
          { id: 'policy', label: 'Consultation policy' },
          { id: 'clinics', label: 'Jammu clinics' },
          { id: 'doctor', label: 'Dr. Cheena Langer' },
        ],
      };
    }
    if (pageFamily === 'doctor') {
      return {
        line: 'Dr. Cheena Langer — credentials, publications, clinical focus & clinic hours.',
        chips: [
          { id: 'context', label: 'Profile shortcuts' },
          { id: 'doctor', label: 'Publications & talks' },
          { id: 'clinics', label: 'Consultation hours' },
          { id: 'policy', label: 'Consultation fee' },
          { id: 'treatments', label: 'Treatments' },
        ],
      };
    }
    if (pageFamily === 'locations' || pageFamily === 'location' || clinicSlug) {
      return {
        line: clinicSlug
          ? `Visiting ${clinicSlug === 'karan-nagar' ? 'Karan Nagar / Amphalla' : 'Paloura Chowk'} — directions, hours & checklist.`
          : 'Compare Jammu branches, directions, consultation hours & arrival prep.',
        chips: [
          { id: 'context', label: 'Visit shortcuts' },
          { id: 'clinics', label: 'Directions & hours' },
          { id: 'policy', label: 'Fee & follow-up' },
          { id: 'booking', label: 'Prepare request' },
          { id: 'doctor', label: 'Dr. Cheena Langer' },
        ],
      };
    }
    if (pageFamily === 'booking' || pageFamily === 'contact') {
      return {
        line: 'Appointment preparation, consultation fee, and consent-controlled WhatsApp request.',
        chips: [
          { id: 'context', label: 'Booking guide' },
          { id: 'policy', label: 'Fee & 10-day follow-up' },
          { id: 'clinics', label: 'Branch hours' },
          { id: 'concerns', label: 'Browse concerns' },
        ],
      };
    }
    if (pageFamily === 'journal') {
      return {
        line: 'The Skin Journal — practical dermatology reading and linked treatment guides.',
        chips: [
          { id: 'context', label: 'Journal articles' },
          { id: 'concerns', label: 'Patient concerns' },
          { id: 'treatments', label: 'Treatment guides' },
          { id: 'doctor', label: 'Author profile' },
        ],
      };
    }
    return {
      line: 'Ask or browse by concern, treatment, doctor profile, Jammu clinics, or visit policy.',
      chips: [
        { id: 'context', label: 'This page' },
        { id: 'concerns', label: 'Concerns' },
        { id: 'treatments', label: 'Treatments' },
        { id: 'clinics', label: 'Clinics' },
        { id: 'policy', label: 'Fees & policy' },
        { id: 'doctor', label: 'Dr. Langer' },
      ],
    };
  }

  function renderChips(selectedId) {
    const { line, chips } = buildContextConfig();
    if (contextLine) contextLine.textContent = line;
    chipsWrap.innerHTML = chips
      .slice(0, 6)
      .map(
        c =>
          `<button type="button" role="tab" class="v22-dew-tab" data-dew-chip="${esc(c.id)}" aria-selected="${
            c.id === selectedId ? 'true' : 'false'
          }">${esc(c.label)}</button>`
      )
      .join('');
  }

  function cardList(items) {
    return `<ul class="v21-dew-list">${items
      .map(
        it =>
          `<li><a class="v21-dew-item" href="${esc(it.url)}"${it.external ? ' target="_blank" rel="noopener"' : ''}${
            it.inPage ? ' data-dew-inpage' : ''
          }><span class="v21-dew-item-copy"><strong>${esc(it.title)}</strong>${
            it.meta ? `<small>${esc(it.meta)}</small>` : ''
          }</span><span class="v21-dew-arrow" aria-hidden="true">&rarr;</span></a></li>`
      )
      .join('')}</ul>`;
  }

  function renderPolicyBlock(data) {
    const p = data.policy;
    const r = data.reception;
    return `
      <div class="v21-dew-card">
        <h3>Consultation fee &amp; follow-up policy</h3>
        <ul class="v21-dew-facts">
          <li><strong>Consultation fee:</strong> ${esc(p.fee)}</li>
          <li><strong>Follow-up included:</strong> ${esc(p.followUp)}</li>
          <li><strong>Confirmation:</strong> ${esc(p.confirmation)}</li>
          <li><strong>What to bring:</strong> ${esc(p.preparation)}</li>
        </ul>
        <div class="v21-dew-inline-actions">
          <a class="v21-dew-pill" href="${esc(r.bookingUrl)}">Prepare appointment request</a>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(r.telHref)}">Call ${esc(r.primaryMobile)}</a>
        </div>
      </div>`;
  }

  function renderClinicsBlock(data) {
    const r = data.reception;
    return `
      <div class="v21-dew-section">
        <h3>Jammu clinics &amp; hours</h3>
        <div class="v21-dew-clinics">
          ${data.clinics
            .map(
              c => `
            <article class="v21-dew-clinic">
              <h4><a href="${esc(c.url)}">${esc(c.name)}</a></h4>
              <p class="v21-dew-addr">${esc(c.address)}</p>
              <p class="v21-dew-hours"><span>Clinic: ${esc(c.clinicHours)}</span> · <span>Dr. Langer: ${esc(c.doctorHours)}</span></p>
              <div class="v21-dew-inline-actions">
                ${c.mapsUrl ? `<a class="v21-dew-pill" href="${esc(c.mapsUrl)}" target="_blank" rel="noopener">Google Maps directions</a>` : ''}
                <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(c.url)}">Branch details</a>
              </div>
            </article>`
            )
            .join('')}
        </div>
        <p class="v21-dew-note">Reception: <a href="${esc(r.telHref)}">${esc(r.primaryMobile)}</a> / ${esc(r.secondaryMobile)} · <a href="${esc(r.whatsappUrl)}" target="_blank" rel="noopener">WhatsApp reception</a></p>
      </div>`;
  }

  function renderDoctorBlock(data) {
    const d = data.doctor;
    const pubs = (d.publications || []).map(w => ({
      title: w.title,
      meta: `${w.date} · ${w.label}`,
      url: w.url,
      external: /^https?:/i.test(w.url || ''),
    }));
    return `
      <div class="v21-dew-card">
        <h3>${esc(d.name)}</h3>
        <p class="v21-dew-lead"><strong>${esc(d.qualifications)}</strong> — ${esc(d.specialty)}</p>
        ${d.shortBio ? `<p class="v21-dew-copy">${esc(d.shortBio)}</p>` : ''}
        <div class="v21-dew-inline-actions">
          <a class="v21-dew-pill" href="${esc(d.url)}">Open full profile</a>
          <a class="v21-dew-pill v21-dew-pill--ghost" href="/book-appointment/">Request consultation</a>
        </div>
      </div>
      ${pubs.length ? `<div class="v21-dew-section"><h3>Selected publications &amp; talks</h3>${cardList(pubs)}</div>` : ''}`;
  }

  function renderContextView(data) {
    const is404 = document.querySelector('.v4-missing') !== null;
    if (is404) {
      pose('search');
      resultsWrap.innerHTML = `
        <div class="v21-dew-card">
          <h3>Let’s get you back on track</h3>
          <p class="v21-dew-copy">Type any skin, hair or clinic topic above, or choose a main section below.</p>
        </div>
        <div class="v21-dew-section">
          <h3>Main sections</h3>
          ${cardList([
            { title: 'Patient concerns (8 areas)', meta: 'Browse by what you notice', url: '/conditions/' },
            { title: 'All 52 treatment guides', meta: 'Medical, laser, hair, aesthetic & surgical', url: '/treatments/' },
            { title: 'Meet Dr. Cheena Langer', meta: 'Qualifications, clinical focus & publications', url: '/dr-cheena-langer/' },
            { title: 'Jammu clinics & directions', meta: 'Karan Nagar / Amphalla & Paloura', url: '/locations/' },
            { title: 'Request an appointment', meta: 'Prepare a request for reception confirmation', url: '/book-appointment/' },
          ])}
        </div>`;
      return;
    }

    if ((pageFamily === 'treatment' || pageFamily === 'article') && liveChapters.length) {
      pose('guides');
      const chapterItems = liveChapters.map((c, idx) => ({
        title: `${String(idx + 1).padStart(2, '0')} · ${c.title}`,
        meta: 'Jump to section on this page',
        url: `#${c.anchor}`,
        inPage: true,
      }));
      resultsWrap.innerHTML = `
        <div class="v21-dew-section">
          <h3>Chapters on this page</h3>
          ${cardList(chapterItems)}
        </div>
        ${renderPolicyBlock(data)}`;
      return;
    }

    if (pageFamily === 'doctor') {
      pose('visit');
      resultsWrap.innerHTML = `
        <div class="v21-dew-section">
          <h3>Jump on Dr. Langer’s profile</h3>
          ${cardList([
            { title: 'Clinical focus', meta: 'Medical, laser, hair & procedural care', url: '#clinical-focus', inPage: true },
            { title: 'Selected work & publications', meta: 'Clinical reports, lectures & articles', url: '#selected-work', inPage: true },
            { title: 'Meet in Jammu', meta: 'Karan Nagar & Paloura consultation slots', url: '#jammu-clinics', inPage: true },
            { title: 'Common questions', meta: 'Consultation & clinic guidance', url: '#visit-questions', inPage: true },
          ])}
        </div>
        ${renderPolicyBlock(data)}`;
      return;
    }

    if (pageFamily === 'locations' || pageFamily === 'location' || clinicSlug) {
      pose('clinics');
      resultsWrap.innerHTML = `
        ${renderClinicsBlock(data)}
        ${renderPolicyBlock(data)}`;
      return;
    }

    if (pageFamily === 'booking' || pageFamily === 'contact') {
      pose('visit');
      resultsWrap.innerHTML = `
        ${renderPolicyBlock(data)}
        <div class="v21-dew-card">
          <h3>How the WhatsApp request works</h3>
          <p class="v21-dew-copy">Use the on-page appointment form to choose your branch and consent to open a prefilled WhatsApp message. You review and send it yourself, and reception confirms availability. Derma Dew never stores your consultation details.</p>
        </div>
        ${renderClinicsBlock(data)}`;
      return;
    }

    if (pageFamily === 'journal') {
      pose('guides');
      resultsWrap.innerHTML = `
        <div class="v21-dew-section">
          <h3>Published Skin Journal articles</h3>
          ${cardList(data.journal.map(j => ({ title: j.title, meta: j.summary, url: j.url })))}
        </div>`;
      return;
    }

    pose('idle');
    const featuredTreatments = data.treatments
      .filter(t => ['acne-treatment', 'hair-fall-treatment', 'melasma-treatment', 'laser-hair-reduction', 'hydrafacial-medifacial', 'paediatric-dermatology'].includes(t.slug))
      .map(t => ({ title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url }));
    resultsWrap.innerHTML = `
      <div class="v21-dew-section">
        <h3>Popular starting points</h3>
        ${cardList([
          { title: 'Start with a concern', meta: 'Browse 8 patient-concern areas', url: '/conditions/' },
          { title: 'Explore 52 treatment guides', meta: 'Medical, laser, hair, aesthetic & surgical care', url: '/treatments/' },
          { title: 'Meet Dr. Cheena Langer', meta: 'MD Dermatology · Laser & hair-transplant specialist', url: '/dr-cheena-langer/' },
          { title: 'Compare Jammu clinics', meta: 'Karan Nagar / Amphalla & Paloura timings & maps', url: '/locations/' },
        ])}
      </div>
      <div class="v21-dew-section">
        <h3>Frequently opened guides</h3>
        ${cardList(featuredTreatments)}
      </div>`;
  }

  function renderView(viewId, data) {
    activeView = viewId;
    renderChips(viewId);
    if (!data) {
      resultsWrap.innerHTML = `<p class="v21-dew-copy">Unable to load site guide index right now. You can browse <a href="/conditions/">Patient concerns</a> or <a href="/treatments/">Treatments</a> directly.</p>`;
      return;
    }
    if (viewId === 'context') {
      renderContextView(data);
    } else if (viewId === 'concerns') {
      pose('search');
      resultsWrap.innerHTML = `<div class="v21-dew-section"><h3>Patient concern areas (8)</h3>${cardList(
        data.concerns.map(c => ({ title: c.title, meta: c.summary, url: c.url }))
      )}</div>`;
    } else if (viewId === 'treatments') {
      pose('guides');
      const featuredSlugs = [
        'acne-treatment', 'acne-scar-treatment', 'melasma-treatment', 'hair-fall-treatment',
        'prp-gfc-hair-treatment', 'laser-hair-reduction', 'botulinum-toxin-dermal-fillers',
        'hifu-treatment', 'hydrafacial-medifacial', 'fungal-infection-treatment', 'paediatric-dermatology',
      ];
      const picks = data.treatments.filter(t => featuredSlugs.includes(t.slug));
      resultsWrap.innerHTML = `
        <div class="v21-dew-section">
          <h3>Key treatment guides (${data.treatments.length} total)</h3>
          ${cardList(picks.map(t => ({ title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url })))}
          <p class="v21-dew-note"><a href="/treatments/">Open the full 52-guide treatment directory &rarr;</a></p>
        </div>`;
    } else if (viewId === 'related') {
      pose('guides');
      const current = data.treatments.find(t => t.slug === pageSlug);
      const related = data.treatments
        .filter(t => t.slug !== pageSlug && (!current || t.group === current.group))
        .slice(0, 6);
      resultsWrap.innerHTML = `
        <div class="v21-dew-section">
          <h3>Related published guides</h3>
          ${cardList(related.map(t => ({ title: t.shortTitle, meta: cleanSummary(t.summary, t.group), url: t.url })))}
        </div>`;
    } else if (viewId === 'clinics') {
      pose('clinics');
      resultsWrap.innerHTML = renderClinicsBlock(data);
    } else if (viewId === 'policy' || viewId === 'booking') {
      pose('visit');
      resultsWrap.innerHTML = renderPolicyBlock(data);
    } else if (viewId === 'doctor') {
      pose('visit');
      resultsWrap.innerHTML = renderDoctorBlock(data);
    } else if (viewId === 'journal') {
      pose('guides');
      resultsWrap.innerHTML = `<div class="v21-dew-section"><h3>The Skin Journal (${data.journal.length} articles)</h3>${cardList(
        data.journal.map(j => ({ title: j.title, meta: j.summary, url: j.url }))
      )}</div>`;
    }
    bodyEl.scrollTop = 0;
    if (moving()) {
      const rows = [...resultsWrap.querySelectorAll('.v21-dew-item, .v21-dew-card, .v21-dew-clinic')].slice(0, 8);
      rows.forEach((row, idx) => {
        row.animate(
          [{ opacity: 0.01, transform: 'translate3d(0, 6px, 0)' }, { opacity: 1, transform: 'translate3d(0, 0, 0)' }],
          { duration: 210, delay: idx * 22, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'backwards' }
        );
      });
    }
  }

  function runDeterministicSearch(rawQuery, data) {
    const query = rawQuery.trim();
    if (!query) {
      renderView(activeView || 'context', data);
      return;
    }
    const lower = query.toLowerCase();
    const rawTokens = lower.split(/[^a-z0-9₹]+/).filter(t => t.length >= 2);
    const expanded = new Set(rawTokens);
    for (const tok of rawTokens) {
      for (const syn of SYNONYMS[tok] || []) {
        syn.split(/\s+/).forEach(w => expanded.add(w.toLowerCase()));
      }
    }
    const tokens = [...expanded];

    const isGuardrail = CLINICAL_GUARDRAIL_RE.test(query);

    const scoreText = (title, bodyText) => {
      const tLow = title.toLowerCase();
      const bLow = bodyText.toLowerCase();
      let score = 0;
      if (tLow.includes(lower)) score += 30;
      for (const tok of rawTokens) {
        if (tLow.includes(tok)) score += 12;
        else if (bLow.includes(tok)) score += 5;
      }
      for (const tok of tokens) {
        if (tLow.includes(tok)) score += 6;
        else if (bLow.includes(tok)) score += 2;
      }
      return score;
    };

    const matchedTreatments = data.treatments
      .map(t => ({
        item: t,
        score: scoreText(t.title + ' ' + t.shortTitle, t.summary + ' ' + (t.chapters || []).map(c => c.title).join(' ')),
      }))
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 6);

    const matchedConcerns = data.concerns
      .map(c => ({ item: c, score: scoreText(c.title, c.summary + ' ' + c.keywords) }))
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 4);

    const matchedJournal = data.journal
      .map(j => ({ item: j, score: scoreText(j.title, j.summary) }))
      .filter(x => x.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 3);

    const wantsPolicy = /\b(fee|fees|cost|charge|charges|500|follow|policy|appointment|book|booking|whatsapp|prepare|bring)\b/i.test(lower);
    const wantsClinics = /\b(clinic|clinics|jammu|karan|amphalla|paloura|address|direction|directions|map|timing|timings|hours|open|phone|call|reception|contact)\b/i.test(lower);
    const wantsDoctor = /\b(doctor|dr|cheena|langer|dermatologist|qualification|degree|publication|publications|talk|lecture|work)\b/i.test(lower);

    let html = '';

    if (isGuardrail) {
      pose('guardrail');
      html += `
        <div class="v21-dew-guardrail-box" role="note">
          <h3>Clinical questions need an in-person assessment</h3>
          <p>Derma Dew is a website guide and cannot diagnose conditions, prescribe medicines, recommend whether a procedure is right for you, accept clinical photographs, or confirm an appointment.</p>
          <p>Read the relevant published guide below to prepare your questions, then contact reception or request a consultation with Dr. Cheena Langer.</p>
          <div class="v21-dew-inline-actions">
            <a class="v21-dew-pill" href="/book-appointment/">Request a consultation</a>
            <a class="v21-dew-pill v21-dew-pill--ghost" href="${esc(data.reception.telHref)}">Call reception</a>
          </div>
        </div>`;
    } else {
      pose(wantsClinics ? 'clinics' : wantsPolicy ? 'visit' : 'search');
    }

    if (wantsPolicy) html += renderPolicyBlock(data);
    if (wantsClinics) html += renderClinicsBlock(data);
    if (wantsDoctor) html += renderDoctorBlock(data);

    if (matchedTreatments.length) {
      html += `<div class="v21-dew-section"><h3>Published treatment guides (${matchedTreatments.length})</h3>${cardList(
        matchedTreatments.map(({ item }) => ({
          title: item.shortTitle,
          meta: cleanSummary(item.summary, item.group),
          url: item.url,
        }))
      )}</div>`;
    }
    if (matchedConcerns.length) {
      html += `<div class="v21-dew-section"><h3>Concern areas</h3>${cardList(
        matchedConcerns.map(({ item }) => ({ title: item.title, meta: item.summary, url: item.url }))
      )}</div>`;
    }
    if (matchedJournal.length) {
      html += `<div class="v21-dew-section"><h3>Skin Journal</h3>${cardList(
        matchedJournal.map(({ item }) => ({ title: item.title, meta: item.summary, url: item.url }))
      )}</div>`;
    }

    if (!html) {
      html = `
        <div class="v21-dew-card">
          <h3>No exact match for “${esc(query)}”</h3>
          <p class="v21-dew-copy">Try simpler terms like <em>acne</em>, <em>hair fall</em>, <em>melasma</em>, <em>laser</em>, <em>HIFU</em>, <em>fees</em>, or <em>Jammu clinics</em>, or search the full site.</p>
          <div class="v21-dew-inline-actions">
            <a class="v21-dew-pill" href="/search/?query=${encodeURIComponent(query)}">Open full site search</a>
            <a class="v21-dew-pill v21-dew-pill--ghost" href="/conditions/">Browse concerns</a>
          </div>
        </div>`;
    }

  function animateResultsReveal() {
    if (!moving()) return;
    const rows = [...resultsWrap.querySelectorAll('.v21-dew-item, .v21-dew-card, .v21-dew-clinic, .v21-dew-guardrail-box')].slice(0, 8);
    rows.forEach((row, idx) => {
      row.animate(
        [{ opacity: 0.01, transform: 'translate3d(0, 6px, 0)' }, { opacity: 1, transform: 'translate3d(0, 0, 0)' }],
        { duration: 220, delay: idx * 24, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'backwards' }
      );
    });
  }

    resultsWrap.innerHTML = html;
    bodyEl.scrollTop = 0;
    animateResultsReveal();
  }

  // Keep mobile sheet comfortably sized when the on-screen virtual keyboard opens
  const syncVisualViewport = () => {
    const vv = window.visualViewport;
    if (vv && sheet && !sheet.hidden) {
      sheet.style.setProperty('--dew-vvh', `${Math.round(vv.height)}px`);
    } else if (sheet) {
      sheet.style.removeProperty('--dew-vvh');
    }
  };
  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', syncVisualViewport);
  }

  async function openSheet(trigger) {
    lastTrigger = trigger || document.activeElement;
    openTriggers.forEach(btn => btn.setAttribute('aria-expanded', 'true'));
    backdrop.hidden = false;
    sheet.hidden = false;
    syncVisualViewport();
    requestAnimationFrame(() => {
      backdrop.classList.add('is-open');
      sheet.classList.add('is-open');
    });
    activateRig();
    renderChips(activeView);
    resultsWrap.innerHTML = `<p class="v21-dew-loading">Loading published clinic guide…</p>`;
    input.focus({ preventScroll: true });
    const data = await ensureIndex();
    if (input.value.trim()) runDeterministicSearch(input.value, data);
    else renderView(activeView, data);
  }

  function closeSheet() {
    if (sheet.hidden) return;
    backdrop.classList.remove('is-open');
    sheet.classList.remove('is-open');
    openTriggers.forEach(btn => btn.setAttribute('aria-expanded', 'false'));
    const finish = () => {
      backdrop.hidden = true;
      sheet.hidden = true;
      if (lastTrigger && lastTrigger.isConnected) lastTrigger.focus({ preventScroll: true });
    };
    if (moving()) setTimeout(finish, 240);
    else finish();
  }

  openTriggers.forEach(btn => {
    btn.addEventListener('click', () => {
      if (sheet.hidden) openSheet(btn);
      else closeSheet();
    });
  });
  closeBtn.addEventListener('click', closeSheet);
  backdrop.addEventListener('click', closeSheet);

  sheet.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      event.preventDefault();
      closeSheet();
    }
  });

  chipsWrap.addEventListener('click', async event => {
    const chip = event.target.closest('[data-dew-chip]');
    if (!chip) return;
    input.value = '';
    clearBtn.hidden = true;
    const data = await ensureIndex();
    renderView(chip.dataset.dewChip, data);
  });

  chipsWrap.addEventListener('keydown', async event => {
    const tabs = [...chipsWrap.querySelectorAll('[data-dew-chip]')];
    const idx = tabs.indexOf(event.target);
    if (idx < 0) return;
    let next = -1;
    if (event.key === 'ArrowRight') next = (idx + 1) % tabs.length;
    else if (event.key === 'ArrowLeft') next = (idx - 1 + tabs.length) % tabs.length;
    else if (event.key === 'Home') next = 0;
    else if (event.key === 'End') next = tabs.length - 1;
    if (next < 0) return;
    event.preventDefault();
    tabs[next].focus();
    input.value = '';
    clearBtn.hidden = true;
    const data = await ensureIndex();
    renderView(tabs[next].dataset.dewChip, data);
  });

  form.addEventListener('submit', async event => {
    event.preventDefault();
    const data = await ensureIndex();
    if (data) runDeterministicSearch(input.value, data);
  });

  input.addEventListener('input', async () => {
    clearBtn.hidden = !input.value.trim();
    const data = await ensureIndex();
    if (data) runDeterministicSearch(input.value, data);
  });

  clearBtn.addEventListener('click', async () => {
    input.value = '';
    clearBtn.hidden = true;
    input.focus();
    const data = await ensureIndex();
    renderView(activeView, data);
  });

  resultsWrap.addEventListener('click', event => {
    const inPageLink = event.target.closest('a[data-dew-inpage]');
    if (inPageLink) {
      closeSheet();
    }
  });
}
