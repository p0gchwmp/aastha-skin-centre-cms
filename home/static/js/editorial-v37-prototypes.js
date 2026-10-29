/**
 * Aastha 2.0 — Prototype Interactions & Kinetic Controls
 * Vanilla JS progressive enhancement with keyboard roving, ARIA live updates,
 * click-safe drag physics, segmented rail progress, and reduced-motion respect.
 */

(function () {
  'use strict';

  // 1. DATA DICTIONARY FOR DIRECTION A: LIVING CLINICAL ATLAS (CONCERN DOSSIER)
  const ATLAS_DATA = {
    acne: {
      img: '/assets/images/visual-cue-sources/acne.webp',
      alt: 'Clinical assessment for acne and post-acne scarring',
      tag: 'Dossier 01 · Follicular & Dermal',
      kicker: 'Clinical Observation · Acne & Scars',
      title: 'Acne & Post-Acne Scarring',
      desc: 'Active breakouts and tethered scars require distinct biological phases. We stabilise follicular inflammation and barrier integrity first, then address rolling, boxcar, or ice-pick architecture according to your skin phototype.',
      point1Title: 'Medical Control & Sebum Regulation',
      point1Desc: 'Targeted topical retinoids, antimicrobial stewardship, and controlled chemical exfoliation to halt new lesion formation.',
      point2Title: 'Staged Collagen Remodelling',
      point2Desc: 'Subcision, medical microneedling, and energy-assisted resurfacing timed carefully to minimise post-inflammatory hyperpigmentation.',
      link: '/concerns/acne-and-acne-scars/',
      linkText: 'Read Clinical Dossier →'
    },
    pigmentation: {
      img: '/assets/images/visual-cue-sources/pigmentation.webp',
      alt: 'Pigmentation and melasma depth assessment visual cue',
      tag: 'Dossier 02 · Melanocytic Care',
      kicker: 'Clinical Observation · Melasma & Dyschromia',
      title: 'Melasma & Stubborn Dyschromia',
      desc: 'Melasma, sun-induced lentigines, and post-inflammatory hyperpigmentation behave differently. Conservative melanocyte stabilisation and strict photoprotection precede any peel or laser toning.',
      point1Title: 'Pigment Depth & Trigger Mapping',
      point1Desc: 'Distinguishing epidermal, dermal, and mixed melasma alongside hormonal, UV, and cosmetic sensitiser evaluation.',
      point2Title: 'Measured Depigmenting Protocols',
      point2Desc: 'Non-rebound topical regimens paired with gentle chemical peels and calibrated Q-switched laser toning.',
      link: '/treatments/pigmentation-treatment/',
      linkText: 'Explore Pigmentation Guide →'
    },
    hair: {
      img: '/assets/images/visual-cues/hair-scalp-care-512.webp',
      alt: 'Scalp dermoscopy and hair restoration visual cue',
      tag: 'Dossier 03 · Medical Trichology',
      kicker: 'Clinical Observation · Hair & Scalp',
      title: 'Hair Loss & Scalp Disorders',
      desc: 'Telogen effluvium, androgenetic pattern thinning, alopecia areata, and scalp dermatitis require distinct medical protocols. Scalp examination and endocrine/nutritional screening guide every plan.',
      point1Title: 'Follicular & Scalp Diagnosis',
      point1Desc: 'Assessment of hair shaft miniaturisation, shedding pattern, and inflammatory scalp conditions.',
      point2Title: 'Medical & Surgical Restoration',
      point2Desc: 'Evidence-based medical therapy, regenerative PRP/GFC sessions, and natural-hairline follicular transplant planning.',
      link: '/treatments/hair-fall-treatment/',
      linkText: 'Explore Hair Fall Guide →'
    },
    allergy: {
      img: '/assets/images/visual-cue-sources/allergy.webp',
      alt: 'Eczema, rosacea and skin barrier clinical care',
      tag: 'Dossier 04 · Barrier & Immunology',
      kicker: 'Clinical Observation · Reactive Skin',
      title: 'Eczema, Rosacea & Barrier Repair',
      desc: 'Atopic flares, allergic contact dermatitis, chronic urticaria, and steroid-damaged facial skin require patient lipid-barrier reconstruction and precise anti-inflammatory stewardship.',
      point1Title: 'Trigger & Allergen Identification',
      point1Desc: 'Careful audit of contact allergens, seasonal flares, and withdrawal from inappropriate topical steroid creams.',
      point2Title: 'Barrier Reconstruction & Calm',
      point2Desc: 'Targeted non-steroidal calcineurin inhibitors, ceramide restoration, and long-term flare prevention.',
      link: '/treatments/contact-dermatitis-treatment/',
      linkText: 'Explore Barrier Care →'
    },
    ageing: {
      img: '/assets/images/visual-cue-sources/ageing.webp',
      alt: 'Pro-ageing collagen remodelling and laser dermatology',
      tag: 'Dossier 05 · Restorative Aesthetics',
      kicker: 'Clinical Observation · Skin Quality',
      title: 'Pro-Ageing & Dermal Remodelling',
      desc: 'We approach facial ageing with anatomical restraint—supporting native collagen, elastin, and hydration while preserving natural expression and skin health.',
      point1Title: 'Structural & Dynamic Assessment',
      point1Desc: 'Evaluating photo-ageing, periorbital hollows, dynamic expression lines, and dermal laxity.',
      point2Title: 'Conservative Procedural Care',
      point2Desc: 'Fractional microneedling RF, medical resurfacing peels, and dermatologist-administered injectable treatments.',
      link: '/treatments/botulinum-toxin-dermal-fillers/',
      linkText: 'Explore Restorative Care →'
    },
    children: {
      img: '/assets/images/visual-cue-sources/children.webp',
      alt: 'Pediatric dermatology and cutaneous infection care',
      tag: 'Dossier 06 · Pediatric & Infectious',
      kicker: 'Clinical Observation · All Ages',
      title: 'Pediatric & Cutaneous Infections',
      desc: 'Children’s skin and recalcitrant fungal or viral infections demand gentle, accurate diagnosis and complete curative courses rather than temporary symptom masking.',
      point1Title: 'Age-Appropriate Clinical Exam',
      point1Desc: 'Gentle evaluation of childhood atopic dermatitis, molluscum, impetigo, birthmarks, and resistant tinea.',
      point2Title: 'Complete Curative Regimens',
      point2Desc: 'Weight-calibrated pediatric prescriptions, family hygiene guidance, and antifungal stewardship.',
      link: '/treatments/fungal-infection-treatment/',
      linkText: 'Explore Pediatric & Infection Care →'
    }
  };

  // 2. TWO-STEP ROUTE FINDER DATA (DIRECTION A)
  const ROUTE_AREA_OPTIONS = {
    face: [
      {
        label: 'Breakouts or pitted scars',
        title: 'Acne & Scar Evaluation',
        copy: 'In-clinic lesion grading, trigger review, and a staged medical + procedural plan tailored to avoid post-inflammatory marks.',
        href: '/concerns/acne-and-acne-scars/',
        cta: 'Open Acne Pathway →'
      },
      {
        label: 'Uneven patches or melasma',
        title: 'Melasma & Pigment Stabilisation',
        copy: 'Epidermal vs. dermal pigment assessment paired with gentle medical depigmenting care and strict UV protection.',
        href: '/treatments/pigmentation-treatment/',
        cta: 'Open Pigment Pathway →'
      },
      {
        label: 'Redness, burning, or sensitivity',
        title: 'Barrier Repair & Rosacea Care',
        copy: 'Calm reactive or steroid-sensitised facial skin with barrier-restoring dermatological regimens.',
        href: '/treatments/contact-dermatitis-treatment/',
        cta: 'Open Barrier Pathway →'
      }
    ],
    scalp: [
      {
        label: 'Hair thinning / shedding',
        title: 'Hair Thinning & Excessive Shedding',
        copy: 'Start with pattern diagnosis, scalp examination, and evidence-based medical or regenerative PRP/GFC options.',
        href: '/treatments/hair-fall-treatment/',
        cta: 'Open Hair Fall Pathway →'
      },
      {
        label: 'Sudden patchy hair loss',
        title: 'Alopecia Areata Evaluation',
        copy: 'Prompt specialist diagnosis and targeted anti-inflammatory management for localized patchy hair loss.',
        href: '/treatments/alopecia-areata-treatment/',
        cta: 'Open Alopecia Pathway →'
      },
      {
        label: 'Receding hairline / restoration',
        title: 'Surgical Hair Restoration',
        copy: 'Donor assessment and natural hairline planning once active shedding has been medically stabilised.',
        href: '/treatments/hair-transplant/',
        cta: 'Open Hair Transplant Guide →'
      }
    ],
    body: [
      {
        label: 'Persistent itchy ring-like rash',
        title: 'Cutaneous Fungal & Eczema Care',
        copy: 'Accurate differentiation between recalcitrant tinea, eczema, and psoriasis with complete curative therapy.',
        href: '/treatments/fungal-infection-treatment/',
        cta: 'Open Rash & Fungal Guide →'
      },
      {
        label: 'Unwanted coarse facial/body hair',
        title: 'Dermatologist Laser Hair Reduction',
        copy: 'Calibrated laser wavelengths and contact cooling supervised for Indian skin phototypes.',
        href: '/treatments/laser-hair-reduction/',
        cta: 'Open Laser Hair Guide →'
      },
      {
        label: 'Skin tags, warts, or benign moles',
        title: 'Precision Minor Dermatosurgery',
        copy: 'Clinical inspection followed by clean radiofrequency or minor excisional removal under local anaesthesia.',
        href: '/treatments/wart-mole-skin-tag-removal/',
        cta: 'Open Minor Surgery Guide →'
      }
    ],
    child: [
      {
        label: 'Dry, itchy childhood eczema flares',
        title: 'Pediatric Atopic & Barrier Care',
        copy: 'Gentle, parent-guided emollient routines and safe flare control designed specifically for infant and child skin.',
        href: '/conditions/',
        cta: 'Open Pediatric Skin Guide →'
      },
      {
        label: 'Contagious bumps or school rashes',
        title: 'Pediatric Viral & Bacterial Skin Care',
        copy: 'Accurate diagnosis and calm treatment for molluscum, impetigo, scabies, and childhood fungal infections.',
        href: '/treatments/fungal-infection-treatment/',
        cta: 'Open Infection Pathway →'
      }
    ]
  };

  // 3. MATRIX DATA FOR DIRECTION B: THE BORDEAUX MONOGRAPH
  const MONO_MATRIX_ZONES = {
    face: {
      img: '/assets/images/visual-cue-sources/acne.webp',
      alt: 'Facial Epidermis and Dermis clinical focus',
      title: 'Facial Epidermis & Dermis',
      desc: 'Precision diagnostic care for inflammatory acne, hormonal breakouts, melasma, post-inflammatory hyperpigmentation, and atrophic acne scarring calibrated for Indian skin phototypes.',
      list: [
        'Medical Acne & Isotretinoin Supervision',
        'Melasma & Pigment Stabilisation Protocols',
        'Subcision & Microneedling Scar Revision',
        'Rosacea & Compromised Barrier Recovery'
      ],
      link: '/concerns/acne-and-acne-scars/',
      linkText: 'Explore Facial Concerns →'
    },
    scalp: {
      img: '/assets/images/visual-cues/hair-scalp-care-512.webp',
      alt: 'Scalp and Follicular Unit clinical focus',
      title: 'Scalp & Follicular Unit',
      desc: 'Comprehensive trichological evaluation for patterned hair thinning, acute telogen shedding, alopecia areata, scalp seborrhoea, and surgical hair transplant restoration.',
      list: [
        'Androgenetic Alopecia & Telogen Effluvium',
        'Autologous PRP & Growth Factor Scalp Therapy',
        'Alopecia Areata Immunomodulatory Care',
        'Follicular Unit Hair Transplant Surgery'
      ],
      link: '/treatments/hair-fall-treatment/',
      linkText: 'Explore Scalp & Hair Care →'
    },
    body: {
      img: '/assets/images/visual-cue-sources/allergy.webp',
      alt: 'Body, Nails and Cutaneous Immunology focus',
      title: 'Body, Nails & Cutaneous Immunology',
      desc: 'Evidence-led medical dermatology for chronic eczema, plaque psoriasis, urticaria, recalcitrant fungal infections, pediatric dermatoses, and nail dystrophy.',
      list: [
        'Atopic & Allergic Contact Dermatitis',
        'Plaque Psoriasis & Chronic Urticaria Care',
        'Recalcitrant Fungal (Tinea) Stewardship',
        'Pediatric Dermatology & Nail Disorders'
      ],
      link: '/treatments/fungal-infection-treatment/',
      linkText: 'Explore Medical Dermatology →'
    },
    surgery: {
      img: '/assets/images/visual-cue-sources/dermatosurgery.webp',
      alt: 'Dermatosurgery and Laser Medicine clinical focus',
      title: 'Dermatosurgery & Laser Medicine',
      desc: 'Dermatologist-performed procedural interventions combining calibrated laser physics with sterile minor surgical technique and realistic downtime planning.',
      list: [
        'Diode & Nd:YAG Laser Hair Reduction',
        'Q-Switched Laser Pigment & Tattoo Toning',
        'Radiofrequency Mole, Wart & Tag Excision',
        'Vitiligo Surgery & Cyst Excision'
      ],
      link: '/treatments/laser-hair-reduction/',
      linkText: 'Explore Lasers & Surgery →'
    }
  };

  document.addEventListener('DOMContentLoaded', function () {
    initAtlasDrawer();
    initAtlasRouteFinder();
    initKineticRails();
    initMatrixBoard();
    initMonographStoryboard();
    initRibbonToggles();
  });

  // 1. ATLAS DRAWER (DIRECTION A)
  function initAtlasDrawer() {
    const tabs = Array.from(document.querySelectorAll('[data-concern-key], [data-atlas-target]'));
    const dossier = document.querySelector('[data-atlas-dossier]');
    if (!tabs.length || !dossier) return;

    function activateTab(tab, focusTab) {
      tabs.forEach(t => {
        const active = t === tab;
        t.classList.toggle('is-active', active);
        t.setAttribute('aria-selected', active ? 'true' : 'false');
        t.setAttribute('tabindex', active ? '0' : '-1');
      });
      if (focusTab) tab.focus();

      const key = tab.getAttribute('data-concern-key') || tab.getAttribute('data-atlas-target');
      const data = ATLAS_DATA[key];
      if (!data) return;

      dossier.setAttribute('data-active-concern', key);
      if (tab.id) dossier.setAttribute('aria-labelledby', tab.id);

      const img = dossier.querySelector('[data-dossier-img]');
      const tag = dossier.querySelector('[data-dossier-tag]');
      const kicker = dossier.querySelector('[data-dossier-kicker]');
      const title = dossier.querySelector('[data-dossier-title]');
      const desc = dossier.querySelector('[data-dossier-desc]');
      const p1Title = dossier.querySelector('[data-dossier-p1-title]');
      const p1Desc = dossier.querySelector('[data-dossier-p1-desc]');
      const p2Title = dossier.querySelector('[data-dossier-p2-title]');
      const p2Desc = dossier.querySelector('[data-dossier-p2-desc]');
      const link = dossier.querySelector('[data-dossier-link]');

      if (img) { img.src = data.img; img.alt = data.alt; }
      if (tag) tag.textContent = data.tag;
      if (kicker) kicker.textContent = data.kicker;
      if (title) title.textContent = data.title;
      if (desc) desc.textContent = data.desc;
      if (p1Title) p1Title.textContent = data.point1Title;
      if (p1Desc) p1Desc.textContent = data.point1Desc;
      if (p2Title) p2Title.textContent = data.point2Title;
      if (p2Desc) p2Desc.textContent = data.point2Desc;
      if (link) { link.href = data.link; link.textContent = data.linkText; }
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener('click', () => activateTab(tab, false));
      tab.addEventListener('keydown', e => {
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') {
          e.preventDefault();
          activateTab(tabs[(idx + 1) % tabs.length], true);
        } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') {
          e.preventDefault();
          activateTab(tabs[(idx - 1 + tabs.length) % tabs.length], true);
        }
      });
    });
  }

  // 2. TWO-STEP ROUTE FINDER (DIRECTION A)
  function initAtlasRouteFinder() {
    const areaBtns = Array.from(document.querySelectorAll('[data-route-area]'));
    const symptomContainer = document.querySelector('[data-route-symptoms]');
    const titleEl = document.querySelector('[data-route-title]');
    const copyEl = document.querySelector('[data-route-copy]');
    const linkEl = document.querySelector('[data-route-link]');
    if (!areaBtns.length || !symptomContainer || !titleEl || !copyEl || !linkEl) return;

    let currentArea = 'face';

    function updateResult(area, idx) {
      const list = ROUTE_AREA_OPTIONS[area] || ROUTE_AREA_OPTIONS.face;
      const item = list[idx] || list[0];
      titleEl.textContent = item.title;
      copyEl.textContent = item.copy;
      linkEl.href = item.href;
      linkEl.textContent = item.cta;
    }

    function renderSymptoms(area) {
      const options = ROUTE_AREA_OPTIONS[area] || ROUTE_AREA_OPTIONS.face;
      symptomContainer.innerHTML = options.map((opt, idx) => `
        <button type="button" class="finder-pill ${idx === 0 ? 'is-active' : ''}" aria-pressed="${idx === 0 ? 'true' : 'false'}" data-symptom-idx="${idx}">
          ${opt.label}
        </button>
      `).join('');

      const symptomBtns = Array.from(symptomContainer.querySelectorAll('[data-symptom-idx]'));
      symptomBtns.forEach(btn => {
        btn.addEventListener('click', () => {
          symptomBtns.forEach(b => {
            b.classList.toggle('is-active', b === btn);
            b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
          });
          updateResult(currentArea, Number(btn.getAttribute('data-symptom-idx') || 0));
        });
      });

      updateResult(currentArea, 0);
    }

    areaBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        currentArea = btn.getAttribute('data-route-area');
        areaBtns.forEach(b => {
          b.classList.toggle('is-active', b === btn);
          b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
        });
        renderSymptoms(currentArea);
      });
    });

    renderSymptoms('face');
  }

  // 3. KINETIC RAIL PHYSICS + PROGRESS BAR (BOTH DIRECTIONS)
  function initKineticRails() {
    const configs = [
      {
        rail: document.querySelector('[data-atlas-rail]'),
        prev: document.querySelector('[data-atlas-rail-prev]'),
        next: document.querySelector('[data-atlas-rail-next]'),
        progress: document.querySelector('[data-atlas-rail-progress]'),
        counter: document.querySelector('[data-atlas-rail-counter]')
      },
      {
        rail: document.querySelector('[data-atelier-folio]'),
        prev: document.querySelector('[data-folio-prev]'),
        next: document.querySelector('[data-folio-next]'),
        progress: document.querySelector('[data-folio-progress]'),
        counter: document.querySelector('[data-folio-counter]')
      }
    ];

    configs.forEach(({ rail, prev, next, progress, counter }) => {
      if (!rail) return;
      const cards = rail.querySelectorAll('article');
      const total = Math.max(1, cards.length);

      let isDown = false;
      let dragged = false;
      let startX = 0;
      let startScrollLeft = 0;

      function updateProgress() {
        const maxScroll = Math.max(1, rail.scrollWidth - rail.clientWidth);
        const ratio = Math.min(1, Math.max(0, rail.scrollLeft / maxScroll));
        if (progress) {
          progress.style.width = `${Math.round(22 + ratio * 78)}%`;
        }
        if (counter) {
          const step = Math.min(total, Math.max(1, Math.round(ratio * (total - 1)) + 1));
          counter.textContent = `0${step} / 0${total}`;
        }
      }

      rail.addEventListener('scroll', updateProgress, { passive: true });
      updateProgress();

      if (prev) {
        prev.addEventListener('click', () => {
          rail.scrollBy({ left: -360, behavior: 'smooth' });
        });
      }
      if (next) {
        next.addEventListener('click', () => {
          rail.scrollBy({ left: 360, behavior: 'smooth' });
        });
      }

      rail.addEventListener('mousedown', e => {
        isDown = true;
        dragged = false;
        rail.classList.add('is-dragging');
        startX = e.clientX;
        startScrollLeft = rail.scrollLeft;
      });

      window.addEventListener('mouseup', () => {
        if (!isDown) return;
        isDown = false;
        rail.classList.remove('is-dragging');
      });

      rail.addEventListener('mousemove', e => {
        if (!isDown) return;
        const delta = e.clientX - startX;
        if (Math.abs(delta) > 5) {
          dragged = true;
          e.preventDefault();
          rail.scrollLeft = startScrollLeft - delta * 1.3;
          updateProgress();
        }
      });

      rail.addEventListener('click', e => {
        if (dragged) {
          e.preventDefault();
          e.stopPropagation();
          dragged = false;
        }
      }, true);
    });
  }

  // 4. DIAGNOSTIC MATRIX BOARD (DIRECTION B)
  function initMatrixBoard() {
    const zoneBtns = Array.from(document.querySelectorAll('[data-matrix-zone]'));
    const stage = document.querySelector('[data-matrix-stage]');
    if (!zoneBtns.length || !stage) return;

    function activateZone(btn) {
      zoneBtns.forEach(b => {
        const active = b === btn;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-selected', active ? 'true' : 'false');
      });

      const key = btn.getAttribute('data-matrix-zone');
      const data = MONO_MATRIX_ZONES[key];
      if (!data) return;

      const img = stage.querySelector('[data-matrix-img]');
      const title = stage.querySelector('[data-matrix-title]');
      const desc = stage.querySelector('[data-matrix-desc]');
      const list = stage.querySelector('[data-matrix-list]');
      const link = stage.querySelector('[data-matrix-link]');

      if (img) { img.src = data.img; img.alt = data.alt; }
      if (title) title.textContent = data.title;
      if (desc) desc.textContent = data.desc;
      if (list) {
        list.innerHTML = data.list.map(item => `<li>${item}</li>`).join('');
      }
      if (link) {
        link.href = data.link;
        link.textContent = data.linkText;
      }
    }

    zoneBtns.forEach(btn => {
      btn.addEventListener('click', () => activateZone(btn));
    });
  }

  // 5. MONOGRAPH INTERACTIVE CONSULTATION STORYBOARD (DIRECTION B)
  function initMonographStoryboard() {
    const items = Array.from(document.querySelectorAll('[data-storyboard-step]'));
    if (!items.length) return;

    items.forEach(item => {
      const trigger = item.querySelector('.sb-trigger');
      if (!trigger) return;
      trigger.addEventListener('click', () => {
        items.forEach(other => {
          const active = other === item;
          other.classList.toggle('is-open', active);
          const btn = other.querySelector('.sb-trigger');
          const panel = other.querySelector('.sb-panel');
          if (btn) btn.setAttribute('aria-expanded', active ? 'true' : 'false');
          if (panel) panel.hidden = !active;
        });
      });
    });
  }

  // 6. SERVICE MARQUEE PAUSE/RESUME TOGGLES
  function initRibbonToggles() {
    const toggles = document.querySelectorAll('[data-marquee-toggle], [data-ribbon-toggle]');
    toggles.forEach(toggle => {
      const root = toggle.closest('[data-marquee-root], section');
      if (!root) return;
      toggle.addEventListener('click', () => {
        const isPaused = root.classList.toggle('is-paused');
        toggle.textContent = isPaused ? 'Resume' : 'Pause';
        toggle.setAttribute('aria-pressed', isPaused ? 'true' : 'false');
        toggle.setAttribute('aria-label', isPaused ? 'Resume clinical specialties ticker' : 'Pause clinical specialties ticker');
      });
    });
  }
})();
