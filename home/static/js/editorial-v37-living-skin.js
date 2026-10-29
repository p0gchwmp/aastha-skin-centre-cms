/**
 * Aastha 2.0 — The Living Skin Editorial (First Two Screens Controller)
 * Implements cover pointer parallax, scroll-progress & watermark drift,
 * accessible marquee toggle, and the signature Typographic Concern Stage
 * with hover, click, keyboard roving, and symptom-level CMS routing.
 */
(function () {
  'use strict';

  const CONCERN_SPREADS = {
    acne: {
      img: '/assets/images/visual-cues/acne-care-512.webp',
      alt: 'Follicular acne inflammation and barrier care visual study',
      folio: 'Folio 01 / Follicular & Sebaceous Study',
      kicker: 'Clinical Perspective · 01',
      pull: 'Control active breakouts first, so today’s inflammation does not become tomorrow’s scar.',
      copy: 'Recurring pimples, comedones, and adult jawline flares stem from distinct follicular and hormonal triggers. We stabilise the barrier and active lesions before sequencing any peel or scar revision.',
      defaultHref: '/treatments/acne-treatment/',
      defaultCta: 'Explore Acne Treatment',
      chips: [
        {
          label: 'Active pimples & blackheads',
          note: 'Focuses on prescription comedolytic care, barrier-safe cleansers, and trigger review.',
          href: '/treatments/acne-treatment/',
          cta: 'Explore Acne Treatment'
        },
        {
          label: 'Adult / hormonal jawline flares',
          note: 'Evaluates cyclical flare patterns, endocrine triggers, and gentle anti-inflammatory protocols.',
          href: '/treatments/acne-treatment/',
          cta: 'Open Adult Acne Guide'
        },
        {
          label: 'Post-acne red or dark marks',
          note: 'Distinguishes flat post-inflammatory erythema/hyperpigmentation from true pitted scars.',
          href: '/treatments/chemical-peels/',
          cta: 'Explore Peel & Mark Care'
        }
      ]
    },
    pigmentation: {
      img: '/assets/images/visual-cues/pigmentation-care-512.webp',
      alt: 'Melasma and epidermal-dermal pigment depth visual study',
      folio: 'Folio 02 / Melanocytic & Phototype Study',
      kicker: 'Clinical Perspective · 02',
      pull: 'Treat the cause and depth of pigment—not just the surface colour.',
      copy: 'Melasma, sun-induced spots, and post-inflammatory darkening behave differently in Indian skin. Conservative melanocyte stabilisation and strict photoprotection precede any peel or laser toning.',
      defaultHref: '/treatments/pigmentation-treatment/',
      defaultCta: 'Explore Pigmentation Care',
      chips: [
        {
          label: 'Symmetric cheek / forehead melasma',
          note: 'Requires long-term pigment suppression, UV/heat shielding, and non-rebound topical care.',
          href: '/treatments/melasma-treatment/',
          cta: 'Open Melasma Pathway'
        },
        {
          label: 'Sun spots & uneven facial tone',
          note: 'Assesses epidermal photo-damage for targeted medical depigmenting or Q-switched laser toning.',
          href: '/treatments/q-switched-laser-toning/',
          cta: 'Explore Laser Toning'
        },
        {
          label: 'Under-eye or perioral darkening',
          note: 'Separates pigmentary, vascular, allergic, and structural causes before advising procedures.',
          href: '/treatments/dark-circles-under-eye-treatment/',
          cta: 'Open Under-Eye Guide'
        }
      ]
    },
    hair: {
      img: '/assets/images/visual-cues/hair-scalp-care-512.webp',
      alt: 'Follicular unit and scalp dermoscopy visual study',
      folio: 'Folio 03 / Trichology & Follicular Study',
      kicker: 'Clinical Perspective · 03',
      pull: 'Hair restoration begins with the shedding pattern and scalp examination.',
      copy: 'Telogen effluvium, patterned androgenetic thinning, alopecia areata, and inflammatory scalp conditions require different medical foundations before considering PRP/GFC or transplant surgery.',
      defaultHref: '/treatments/hair-fall-treatment/',
      defaultCta: 'Explore Hair Fall Care',
      chips: [
        {
          label: 'Diffuse shedding or thinning',
          note: 'Evaluates telogen effluvium triggers, nutritional/endocrine factors, and follicular density.',
          href: '/treatments/hair-fall-treatment/',
          cta: 'Open Hair Fall Pathway'
        },
        {
          label: 'Sudden coin-shaped patchy loss',
          note: 'Prompt dermatological diagnosis and targeted immunomodulatory care for alopecia areata.',
          href: '/treatments/alopecia-areata-treatment/',
          cta: 'Open Alopecia Areata Guide'
        },
        {
          label: 'Receding hairline / transplant',
          note: 'Considers PRP/GFC support or follicular unit hair transplant once active loss is stabilised.',
          href: '/treatments/hair-transplant/',
          cta: 'Explore Hair Transplant'
        }
      ]
    },
    scars: {
      img: '/assets/images/visual-cues/scars-texture-skin-quality-512.webp',
      alt: 'Atrophic acne scar architecture and dermal remodelling visual study',
      folio: 'Folio 04 / Dermal Collagen Architecture',
      kicker: 'Clinical Perspective · 04',
      pull: 'Scar subtype dictates the strategy—one device rarely treats every scar.',
      copy: 'Rolling, boxcar, ice-pick, and keloid scars tether or thicken the dermis in distinct ways. Effective revision often sequences subcision, microneedling RF, or focal resurfacing.',
      defaultHref: '/treatments/acne-scar-treatment/',
      defaultCta: 'Explore Scar Revision',
      chips: [
        {
          label: 'Rolling or tethered depressions',
          note: 'Releases fibrous bands beneath the scar prior to collagen-inducing fractional procedures.',
          href: '/treatments/acne-scar-treatment/',
          cta: 'Open Acne Scar Guide'
        },
        {
          label: 'Boxcar scars & enlarged pores',
          note: 'Staged fractional microneedling radiofrequency (MNRF) calibrated for Indian skin phototypes.',
          href: '/treatments/mnrf-treatment/',
          cta: 'Explore MNRF Treatment'
        },
        {
          label: 'Raised keloid or hypertrophic scars',
          note: 'Intralesional medical therapy and conservative scar-flattening protocols.',
          href: '/treatments/keloid-hypertrophic-scar-treatment/',
          cta: 'Open Keloid Scar Guide'
        }
      ]
    },
    medical: {
      img: '/assets/images/visual-cues/allergy-inflammatory-rashes-512.webp',
      alt: 'Medical dermatology rash, eczema and barrier visual study',
      folio: 'Folio 05 / Cutaneous Immunology & Mycology',
      kicker: 'Clinical Perspective · 05',
      pull: 'Look-alike rashes have different causes—avoid steroid-combination guesswork.',
      copy: 'Fungal tinea, eczema, contact allergy, psoriasis, urticaria, and paediatric skin conditions can look similar at first glance but worsen when treated with unprescribed mixed creams.',
      defaultHref: '/conditions/',
      defaultCta: 'Explore Medical Dermatology',
      chips: [
        {
          label: 'Itchy ringworm / fungal rash',
          note: 'Complete antifungal stewardship for recurrent tinea and steroid-modified skin infections.',
          href: '/treatments/fungal-infection-treatment/',
          cta: 'Open Fungal Care Guide'
        },
        {
          label: 'Eczema, allergy or hives',
          note: 'Identifies contact triggers, calms acute flares, and rebuilds the epidermal lipid barrier.',
          href: '/treatments/eczema-atopic-dermatitis-treatment/',
          cta: 'Open Eczema & Allergy Guide'
        },
        {
          label: 'Scaly plaques or vitiligo patches',
          note: 'Long-term, structured medical dermatology for psoriasis, lichen planus, and vitiligo.',
          href: '/treatments/psoriasis-treatment/',
          cta: 'Explore Chronic Skin Care'
        }
      ]
    },
    lasers: {
      img: '/assets/images/visual-cues/advanced-laser-care-512.webp',
      alt: 'Calibrated dermatology laser and skin quality visual study',
      folio: 'Folio 06 / Optical Physics & Restorative Care',
      kicker: 'Clinical Perspective · 06',
      pull: 'Technology needs a clinical indication, calibrated fluence, and restraint.',
      copy: 'From diode laser hair reduction to Q-switched toning, minor dermatosurgery, and conservative injectable care, parameters are chosen around your skin phototype and realistic downtime.',
      defaultHref: '/treatments/laser-hair-reduction/',
      defaultCta: 'Explore Laser & Aesthetic Care',
      chips: [
        {
          label: 'Unwanted facial or body hair',
          note: 'Dermatologist-supervised laser hair reduction with contact cooling and phototype calibration.',
          href: '/treatments/laser-hair-reduction/',
          cta: 'Open Laser Hair Guide'
        },
        {
          label: 'Fine lines, firmness & injectables',
          note: 'Anatomically conservative botulinum toxin, dermal fillers, and RF skin tightening.',
          href: '/treatments/botulinum-toxin-dermal-fillers/',
          cta: 'Explore Restorative Care'
        },
        {
          label: 'Moles, warts, tags or tattoos',
          note: 'Sterile minor dermatosurgery, radiofrequency excision, and Q-switched tattoo removal.',
          href: '/treatments/wart-mole-skin-tag-removal/',
          cta: 'Open Minor Procedures'
        }
      ]
    }
  };

  document.addEventListener('DOMContentLoaded', function () {
    const root = document.querySelector('[data-lse-root]');
    if (!root) return;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

    initScrollChoreography(root, reducedMotion);
    initCoverParallax(root, reducedMotion);
    initMarquee();
    initConcernStage(reducedMotion);
  });

  function initScrollChoreography(root, reducedMotion) {
    const progressEl = document.querySelector('[data-lse-progress]');
    let rafId = 0;

    function update() {
      rafId = 0;
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const pct = Math.min(100, Math.max(0, (window.scrollY / maxScroll) * 100));
      if (progressEl) {
        progressEl.style.width = `${pct.toFixed(1)}%`;
      }
      if (!reducedMotion.matches) {
        const shift = Math.max(-180, Math.min(40, -window.scrollY * 0.16));
        root.style.setProperty('--lse-scroll-shift', `${shift.toFixed(1)}px`);
      }
    }

    function requestUpdate() {
      if (!rafId) rafId = window.requestAnimationFrame(update);
    }

    window.addEventListener('scroll', requestUpdate, { passive: true });
    window.addEventListener('resize', requestUpdate, { passive: true });
    update();
  }

  function initCoverParallax(root, reducedMotion) {
    const cover = root.querySelector('[data-lse-cover]');
    if (!cover || !window.matchMedia('(hover: hover)').matches) return;

    cover.addEventListener('pointermove', function (e) {
      if (reducedMotion.matches) return;
      const rect = cover.getBoundingClientRect();
      const nx = (e.clientX - rect.left) / Math.max(1, rect.width) - 0.5;
      const ny = (e.clientY - rect.top) / Math.max(1, rect.height) - 0.5;
      root.style.setProperty('--lse-ptr-x', `${(nx * 22).toFixed(1)}px`);
      root.style.setProperty('--lse-ptr-y', `${(ny * 16).toFixed(1)}px`);
    }, { passive: true });

    cover.addEventListener('pointerleave', function () {
      root.style.setProperty('--lse-ptr-x', '0px');
      root.style.setProperty('--lse-ptr-y', '0px');
    });
  }

  function initMarquee() {
    const marquee = document.querySelector('[data-lse-marquee]');
    const btn = document.querySelector('[data-lse-marquee-toggle]');
    if (!marquee || !btn) return;

    btn.addEventListener('click', function () {
      const paused = marquee.classList.toggle('is-paused');
      btn.setAttribute('aria-pressed', paused ? 'true' : 'false');
      btn.textContent = paused ? 'Resume' : 'Pause';
      btn.setAttribute(
        'aria-label',
        paused ? 'Resume scrolling dermatology specialties' : 'Pause scrolling dermatology specialties'
      );
    });
  }

  function initConcernStage(reducedMotion) {
    const stage = document.querySelector('[data-lse-stage]');
    const lens = document.querySelector('[data-lse-lens]');
    const rows = Array.from(document.querySelectorAll('[data-lse-concern]'));
    if (!stage || !lens || !rows.length) return;

    const imgEl = lens.querySelector('[data-lse-img]');
    const folioEl = lens.querySelector('[data-lse-folio]');
    const kickerEl = lens.querySelector('[data-lse-kicker]');
    const pullEl = lens.querySelector('[data-lse-pull]');
    const copyEl = lens.querySelector('[data-lse-copy]');
    const chipsWrap = lens.querySelector('[data-lse-chips]');
    const chipNoteEl = lens.querySelector('[data-lse-chip-note]');
    const linkEl = lens.querySelector('[data-lse-link]');
    const linkTextEl = lens.querySelector('[data-lse-link-text]');

    let currentKey = 'acne';

    function renderChips(data) {
      if (!chipsWrap || !data.chips) return;
      chipsWrap.innerHTML = data.chips
        .map(
          (chip, idx) => `
          <button type="button" class="lse-chip ${idx === 0 ? 'is-selected' : ''}" aria-pressed="${idx === 0 ? 'true' : 'false'}" data-lse-chip="${idx}">
            ${chip.label}
          </button>
        `
        )
        .join('');

      const first = data.chips[0];
      if (chipNoteEl && first) chipNoteEl.textContent = first.note;
      if (linkEl && first) linkEl.href = first.href;
      if (linkTextEl && first) linkTextEl.textContent = first.cta;

      const chipBtns = Array.from(chipsWrap.querySelectorAll('[data-lse-chip]'));
      chipBtns.forEach((btn) => {
        btn.addEventListener('click', function () {
          const idx = Number(btn.getAttribute('data-lse-chip') || 0);
          const chosen = data.chips[idx] || data.chips[0];
          chipBtns.forEach((b) => {
            const active = b === btn;
            b.classList.toggle('is-selected', active);
            b.setAttribute('aria-pressed', active ? 'true' : 'false');
          });
          if (chipNoteEl && chosen) chipNoteEl.textContent = chosen.note;
          if (linkEl && chosen) linkEl.href = chosen.href;
          if (linkTextEl && chosen) linkTextEl.textContent = chosen.cta;
        });
      });
    }

    function activateConcern(row, focusRow) {
      const key = row.getAttribute('data-lse-concern');
      const data = CONCERN_SPREADS[key];
      if (!data) return;

      rows.forEach((r) => {
        const active = r === row;
        r.classList.toggle('is-active', active);
        r.setAttribute('aria-selected', active ? 'true' : 'false');
        r.setAttribute('tabindex', active ? '0' : '-1');
      });
      if (focusRow) row.focus();

      if (key === currentKey) return;
      currentKey = key;

      stage.setAttribute('data-active-concern', key);
      if (row.id) lens.setAttribute('aria-labelledby', row.id);

      if (imgEl) {
        imgEl.src = data.img;
        imgEl.alt = data.alt;
      }
      if (folioEl) folioEl.textContent = data.folio;
      if (kickerEl) kickerEl.textContent = data.kicker;
      if (pullEl) pullEl.textContent = data.pull;
      if (copyEl) copyEl.textContent = data.copy;

      renderChips(data);

      if (!reducedMotion.matches) {
        window.dispatchEvent(
          new CustomEvent('aastha:v37-motion', {
            detail: { kind: 'swap', target: lens }
          })
        );
      }
    }

    const canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
    let hoverTimer = 0;

    rows.forEach((row, index) => {
      row.addEventListener('click', () => {
        if (hoverTimer) clearTimeout(hoverTimer);
        activateConcern(row, false);
      });

      if (canHover) {
        row.addEventListener('pointerenter', () => {
          if (hoverTimer) clearTimeout(hoverTimer);
          hoverTimer = window.setTimeout(() => {
            activateConcern(row, false);
          }, 160);
        });
        row.addEventListener('pointerleave', () => {
          if (hoverTimer) {
            clearTimeout(hoverTimer);
            hoverTimer = 0;
          }
        });
      }

      row.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') {
          e.preventDefault();
          activateConcern(rows[(index + 1) % rows.length], true);
        } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') {
          e.preventDefault();
          activateConcern(rows[(index - 1 + rows.length) % rows.length], true);
        } else if (e.key === 'Home') {
          e.preventDefault();
          activateConcern(rows[0], true);
        } else if (e.key === 'End') {
          e.preventDefault();
          activateConcern(rows[rows.length - 1], true);
        }
      });
    });

    // Ensure initial chip handlers are bound on first load
    renderChips(CONCERN_SPREADS.acne);
  }
})();
