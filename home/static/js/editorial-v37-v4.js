/**
 * AASTHA 2.0 — V4 ART-DIRECTION OVERHAUL
 * Interactive behaviour for ?prototype=art-direction-v4
 * Light-first atmospheric shifts, clinical lens switcher, concern spread, and folio rail
 */
(function () {
  'use strict';

  var shell = document.querySelector('[data-v4-shell]');
  if (!shell) return;

  var prefersReducedMotion =
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* --------------------------------------------------------------------------
   * 1. TYPOGRAPHY STUDY SWITCHER (?type=A|B|C)
   * -------------------------------------------------------------------------- */
  var typePills = Array.prototype.slice.call(
    shell.querySelectorAll('[data-v4-type-select]')
  );

  function setTypographyTreatment(code, updateHistory) {
    var normalized = (code || 'A').toUpperCase();
    if (normalized !== 'A' && normalized !== 'B' && normalized !== 'C') {
      normalized = 'A';
    }
    shell.setAttribute('data-v4-type', normalized);
    typePills.forEach(function (pill) {
      var isMatch = pill.getAttribute('data-v4-type-select') === normalized;
      pill.setAttribute('aria-current', isMatch ? 'true' : 'false');
    });
    if (updateHistory && window.history && window.history.replaceState) {
      try {
        var url = new URL(window.location.href);
        url.searchParams.set('type', normalized);
        window.history.replaceState({}, '', url.toString());
      } catch (err) {
        // Ignore URL errors in older environments
      }
    }
  }

  try {
    var initialParams = new URLSearchParams(window.location.search);
    var requestedType = initialParams.get('type');
    if (requestedType) {
      setTypographyTreatment(requestedType, false);
    }
  } catch (e) {
    // Fallback to server-rendered attribute
  }

  typePills.forEach(function (pill) {
    pill.addEventListener('click', function (ev) {
      ev.preventDefault();
      var code = pill.getAttribute('data-v4-type-select');
      setTypographyTreatment(code, true);
    });
  });

  /* --------------------------------------------------------------------------
   * 2. HERO CLINICAL LENS SWITCHER (3 Lenses -> Photo + Caption + Summary)
   * -------------------------------------------------------------------------- */
  var LENS_DATA = {
    acne: {
      img: '/assets/images/v4-editorial/skin-freckles-closeup.jpg',
      alt: 'Warm natural-light editorial close-up showing authentic facial skin texture and freckles',
      tag: 'Study I · Barrier & Texture',
      caption: 'Close-up skin texture study · Editorial mood study',
      summary:
        'Inflammatory acne, post-acne erythema, and atrophic textural scarring evaluated by scar depth and barrier tolerance before combining medical regimens, chemical peels, or fractional laser revision.',
      routeText: 'Explore Acne & Scar Revision Protocol →',
      routeHref: '/treatments/acne-scar-treatment/'
    },
    pigment: {
      img: '/assets/images/v4-editorial/skin-warm-profile.jpg',
      alt: 'Close-up editorial portrait in warm light showing natural freckles and pigment variation',
      tag: 'Study II · Melanin & Tone',
      caption: 'Close-up pigment & freckle study · Editorial mood study',
      summary:
        'Melasma, sun-induced lentigines, and post-inflammatory hyperpigmentation assessed for epidermal versus dermal depth in Indian phototypes before selecting topical depigmenting care or Q-switched laser toning.',
      routeText: 'Explore Melasma & Pigment Care →',
      routeHref: '/treatments/q-switched-laser-toning/'
    },
    hair: {
      img: '/assets/images/v4-editorial/hair-crown-sunlight.jpg',
      alt: 'Warm sunlight editorial study of natural hair density and crown texture',
      tag: 'Study III · Follicular Density',
      caption: 'Crown & hair fibre study · Editorial mood study',
      summary:
        'Telogen effluvium, androgenetic patterning, and inflammatory scalp conditions investigated through clinical trichoscopy, nutritional screening, medical therapy, PRP, or surgical restoration.',
      routeText: 'Explore Hair & Scalp Restoration →',
      routeHref: '/treatments/hair-fall-treatment/'
    }
  };

  var lensTabs = Array.prototype.slice.call(
    shell.querySelectorAll('[data-v4-lens-tab]')
  );
  var heroStudyImg = shell.querySelector('[data-v4-hero-img]');
  var heroStudyTag = shell.querySelector('[data-v4-hero-tag]');
  var heroStudyCaption = shell.querySelector('[data-v4-hero-caption]');
  var heroLensSummary = shell.querySelector('[data-v4-lens-summary]');
  var heroLensRoute = shell.querySelector('[data-v4-lens-route]');

  function activateHeroLens(lensKey) {
    var data = LENS_DATA[lensKey];
    if (!data) return;

    lensTabs.forEach(function (tab) {
      var active = tab.getAttribute('data-v4-lens-tab') === lensKey;
      tab.setAttribute('aria-selected', active ? 'true' : 'false');
    });

    if (heroStudyImg) {
      if (!prefersReducedMotion) {
        heroStudyImg.style.opacity = '0.35';
      }
      setTimeout(
        function () {
          heroStudyImg.src = data.img;
          heroStudyImg.alt = data.alt;
          if (!prefersReducedMotion) {
            heroStudyImg.style.opacity = '1';
          }
        },
        prefersReducedMotion ? 0 : 120
      );
    }
    if (heroStudyTag) heroStudyTag.textContent = data.tag;
    if (heroStudyCaption) heroStudyCaption.textContent = data.caption;
    if (heroLensSummary) heroLensSummary.textContent = data.summary;
    if (heroLensRoute) {
      heroLensRoute.textContent = data.routeText;
      heroLensRoute.setAttribute('href', data.routeHref);
    }
  }

  lensTabs.forEach(function (tab, idx) {
    tab.addEventListener('click', function () {
      activateHeroLens(tab.getAttribute('data-v4-lens-tab'));
    });
    tab.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
        ev.preventDefault();
        var dir = ev.key === 'ArrowRight' ? 1 : -1;
        var nextIdx = (idx + dir + lensTabs.length) % lensTabs.length;
        lensTabs[nextIdx].focus();
        activateHeroLens(lensTabs[nextIdx].getAttribute('data-v4-lens-tab'));
      }
    });
  });

  /* --------------------------------------------------------------------------
   * 3. MARQUEE PAUSE / RESUME TOGGLE
   * -------------------------------------------------------------------------- */
  var marqueeSection = shell.querySelector('[data-v4-marquee]');
  var marqueeToggle = shell.querySelector('[data-v4-marquee-toggle]');

  if (marqueeSection && marqueeToggle) {
    marqueeToggle.addEventListener('click', function () {
      var paused = marqueeSection.getAttribute('data-marquee-paused') === 'true';
      var nextState = !paused;
      marqueeSection.setAttribute('data-marquee-paused', nextState ? 'true' : 'false');
      marqueeToggle.setAttribute('aria-pressed', nextState ? 'true' : 'false');
      marqueeToggle.textContent = nextState ? 'Resume Ticker' : 'Pause Ticker';
    });
  }

  /* --------------------------------------------------------------------------
   * 4. INTERACTIVE CONCERN EXPLORER (6 Light-First Editorial Spreads)
   * -------------------------------------------------------------------------- */
  var CONCERN_SPREADS = [
    {
      key: 'acne',
      num: '01',
      bg: '#F7F4ED',
      kicker: 'Spread 01 · Epidermal & Dermal Revision',
      title: 'Acne & Post-Acne Scarring',
      quote:
        '“Active breakouts and deeper textural scars require different timelines—we calm follicular inflammation first so subsequent scar revision heals predictably.”',
      body:
        'Whether dealing with persistent adult acne, recurrent comedones, or rolling and boxcar scars, consultation begins by grading active inflammation and barrier resilience before sequencing medical therapy, controlled chemical peels, or fractional microneedling radiofrequency (MNRF).',
      img: '/assets/images/v4-editorial/skin-natural-light.jpg',
      imgAlt: 'Natural-light portrait illustrating calm facial skin texture and barrier clarity',
      imgCaption: 'Plate 01 — Natural daylight skin texture study',
      ctaText: 'Consult on Acne & Scars',
      ctaHref: '/treatments/acne-scar-treatment/',
      pathways: [
        { label: 'Active Inflammatory & Comedonal Acne Care', href: '/treatments/acne-treatment/' },
        { label: 'Atrophic Acne Scar Revision & Fractional Protocols', href: '/treatments/acne-scar-treatment/' },
        { label: 'Microneedling Radiofrequency (MNRF) Remodelling', href: '/treatments/mnrf-treatment/' }
      ]
    },
    {
      key: 'pigmentation',
      num: '02',
      bg: '#F3E4DE',
      kicker: 'Spread 02 · Pigment Depth & Tone Clarity',
      title: 'Pigmentation, Melasma & Uneven Tone',
      quote:
        '“In Indian skin tones, aggressive peeling or over-lasering can trigger rebound pigment. Gentle, staged melanin regulation protects the surrounding complexion.”',
      body:
        'Hormonal melasma, UV-induced sun spots, and post-inflammatory dark marks sit at different layers of the epidermis and dermis. Dr. Cheena Langer maps pigment depth and sun-exposure habits to pair photoprotection and topical actives with conservative Q-switched laser toning or medical peels.',
      img: '/assets/images/v4-editorial/skin-warm-profile.jpg',
      imgAlt: 'Close-up warm daylight portrait showing natural freckles and skin tone nuance',
      imgCaption: 'Plate 02 — Epidermal pigment & tone study',
      ctaText: 'Consult on Pigmentation',
      ctaHref: '/treatments/q-switched-laser-toning/',
      pathways: [
        { label: 'Q-Switched Nd:YAG Laser Toning for Pigment & Melasma', href: '/treatments/q-switched-laser-toning/' },
        { label: 'Dermatologist-Guided Medical Chemical Peels', href: '/treatments/chemical-peels/' },
        { label: 'Periorbital Dark Circles & Under-Eye Care', href: '/treatments/dark-circles-under-eye-treatment/' }
      ]
    },
    {
      key: 'hair',
      num: '03',
      bg: '#EFE9DF',
      kicker: 'Spread 03 · Trichology & Follicular Cycles',
      title: 'Hair Fall, Scalp Health & Restoration',
      quote:
        '“Shedding is a symptom, not a single diagnosis. Identifying whether the follicle is in telogen stress, miniaturisation, or scalp inflammation guides every decision.”',
      body:
        'From diffuse post-illness shedding and nutritional telogen effluvium to male and female pattern thinning, scalp evaluation distinguishes reversible shedding from progressive miniaturisation—combining targeted medical therapy, platelet-rich plasma (PRP), or hair transplant planning.',
      img: '/assets/images/v4-editorial/hair-crown-sunlight.jpg',
      imgAlt: 'Warm sunlit study of crown hair density and natural strand texture',
      imgCaption: 'Plate 03 — Crown density & follicular rhythm study',
      ctaText: 'Consult on Hair & Scalp',
      ctaHref: '/treatments/hair-fall-treatment/',
      pathways: [
        { label: 'Medical Hair Fall & Thinning Evaluation', href: '/treatments/hair-fall-treatment/' },
        { label: 'Alopecia Areata & Patchy Hair Loss Care', href: '/treatments/alopecia-areata-treatment/' },
        { label: 'Surgical Hair Transplant Consultation', href: '/treatments/hair-transplant/' }
      ]
    },
    {
      key: 'calm-skin',
      num: '04',
      bg: '#E8EEE6',
      kicker: 'Spread 04 · Clinical & Barrier Dermatology',
      title: 'Eczema, Psoriasis & Sensitive Skin',
      quote:
        '“Chronic rashes and reactive barriers need calm, structured medical stewardship—relieving itch and flares while tapering safely to maintenance care.”',
      body:
        'Core medical dermatology remains the foundation of Aastha Skin Centre. Patients across Jammu visit for contact dermatitis, atopic eczema, psoriasis plaques, urticaria, fungal infections, and pediatric skin conditions requiring accurate clinical diagnosis rather than over-the-counter steroid misuse.',
      img: '/assets/images/v4-editorial/space-travertine-daylight.jpg',
      imgAlt: 'Minimalist warm stone architectural sanctuary with natural daylight and greenery',
      imgCaption: 'Plate 04 — Calm architectural stone & daylight study',
      ctaText: 'Consult on Medical Dermatology',
      ctaHref: '/treatments/contact-dermatitis-treatment/',
      pathways: [
        { label: 'Contact Dermatitis, Eczema & Barrier Repair', href: '/treatments/contact-dermatitis-treatment/' },
        { label: 'Chronic Plaque & Scalp Psoriasis Management', href: '/treatments/psoriasis-treatment/' },
        { label: 'Fungal & Superficial Cutaneous Infection Care', href: '/treatments/fungal-infection-treatment/' }
      ]
    },
    {
      key: 'laser',
      num: '05',
      bg: '#F1EBE0',
      kicker: 'Spread 05 · Selective Photothermolysis',
      title: 'Precision Laser Dermatology',
      quote:
        '“Laser parameters—wavelength, pulse duration, and cooling—must be calibrated to each patient’s skin phototype and hair or pigment target.”',
      body:
        'Every laser procedure at Aastha is supervised with strict attention to Indian skin safety. Protocols span long-pulse laser hair reduction for coarse facial or body hair, Q-switched pigment and tattoo clearance, and minor dermatosurgical removal of benign skin tags, warts, and moles.',
      img: '/assets/images/v4-editorial/still-amber-apothecary.jpg',
      imgAlt: 'Unbranded amber apothecary bottle on warm wood with directional sunlight shadow',
      imgCaption: 'Plate 05 — Optical light & amber refraction still life',
      ctaText: 'Consult on Laser Protocols',
      ctaHref: '/treatments/laser-hair-reduction/',
      pathways: [
        { label: 'Long-Pulse Medical Laser Hair Reduction', href: '/treatments/laser-hair-reduction/' },
        { label: 'Laser Tattoo & Deep Pigment Clearance', href: '/treatments/laser-tattoo-removal/' },
        { label: 'Dermatosurgical Wart, Mole & Skin Tag Removal', href: '/treatments/wart-mole-skin-tag-removal/' }
      ]
    },
    {
      key: 'aesthetics',
      num: '06',
      bg: '#F4EAE6',
      kicker: 'Spread 06 · Restrained Dermato-Cosmetics',
      title: 'Restrained Injectable & Age-Supportive Care',
      quote:
        '“Good aesthetic dermatology never announces itself; it softens fatigue and restores structural balance while preserving natural facial expression.”',
      body:
        'When patients seek age-supportive care, Dr. Cheena Langer prioritises skin quality, collagen integrity, and conservative dosing—offering botulinum toxin for dynamic expression lines, targeted hyaluronic acid support, and collagen-remodelling energy treatments with full anatomical transparency.',
      img: '/assets/images/v4-editorial/still-linen-eucalyptus.jpg',
      imgAlt: 'Unbranded glass dropper on warm wooden disc with natural linen and eucalyptus leaf',
      imgCaption: 'Plate 06 — Formulation & natural linen still life',
      ctaText: 'Consult on Aesthetic Care',
      ctaHref: '/treatments/botulinum-toxin-dermal-fillers/',
      pathways: [
        { label: 'Botulinum Toxin & Restrained Dermal Filler Care', href: '/treatments/botulinum-toxin-dermal-fillers/' },
        { label: 'Collagen Remodelling via Fractional MNRF', href: '/treatments/mnrf-treatment/' },
        { label: 'Book an In-Clinic Assessment with Dr. Cheena Langer', href: '/book-appointment/' }
      ]
    }
  ];

  var concernsSection = shell.querySelector('[data-v4-concerns]');
  var concernTabs = Array.prototype.slice.call(
    shell.querySelectorAll('[data-v4-concern-tab]')
  );
  var concernPills = Array.prototype.slice.call(
    shell.querySelectorAll('[data-v4-concern-pill]')
  );
  var concernImg = shell.querySelector('[data-v4-concern-img]');
  var concernCaption = shell.querySelector('[data-v4-concern-caption]');
  var concernKicker = shell.querySelector('[data-v4-concern-kicker]');
  var concernHeading = shell.querySelector('[data-v4-concern-heading]');
  var concernQuote = shell.querySelector('[data-v4-concern-quote]');
  var concernBody = shell.querySelector('[data-v4-concern-body]');
  var concernPathways = shell.querySelector('[data-v4-concern-pathways]');
  var concernCta = shell.querySelector('[data-v4-concern-cta]');
  var concernNextBtn = shell.querySelector('[data-v4-concern-next]');
  var currentConcernIndex = 0;

  function selectConcernSpread(index) {
    var safeIndex = (index + CONCERN_SPREADS.length) % CONCERN_SPREADS.length;
    currentConcernIndex = safeIndex;
    var item = CONCERN_SPREADS[safeIndex];

    if (concernsSection) {
      concernsSection.style.setProperty('--v4-stage-bg', item.bg);
      concernsSection.setAttribute('data-active-concern', item.key);
    }

    concernTabs.forEach(function (tab, idx) {
      tab.setAttribute('aria-selected', idx === safeIndex ? 'true' : 'false');
    });
    concernPills.forEach(function (pill, idx) {
      pill.setAttribute('aria-selected', idx === safeIndex ? 'true' : 'false');
    });

    if (concernImg) {
      if (!prefersReducedMotion) {
        concernImg.style.opacity = '0.35';
      }
      setTimeout(
        function () {
          concernImg.src = item.img;
          concernImg.alt = item.imgAlt;
          if (!prefersReducedMotion) {
            concernImg.style.opacity = '1';
          }
        },
        prefersReducedMotion ? 0 : 110
      );
    }
    if (concernCaption) concernCaption.textContent = item.imgCaption;
    if (concernKicker) concernKicker.textContent = item.kicker;
    if (concernHeading) concernHeading.textContent = item.title;
    if (concernQuote) concernQuote.textContent = item.quote;
    if (concernBody) concernBody.textContent = item.body;
    if (concernCta) {
      concernCta.textContent = item.ctaText;
      concernCta.setAttribute('href', item.ctaHref);
    }

    if (concernPathways) {
      concernPathways.innerHTML = item.pathways
        .map(function (p) {
          return (
            '<li class="v4-pathway-item">' +
            '<a class="v4-pathway-link" href="' +
            p.href +
            '">' +
            '<span>' +
            p.label +
            '</span>' +
            '<span aria-hidden="true">→</span>' +
            '</a>' +
            '</li>'
          );
        })
        .join('');
    }
  }

  concernTabs.forEach(function (tab, idx) {
    tab.addEventListener('click', function () {
      selectConcernSpread(idx);
    });
    tab.addEventListener('mouseenter', function () {
      if (window.innerWidth > 960) {
        selectConcernSpread(idx);
      }
    });
    tab.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        ev.preventDefault();
        var delta = ev.key === 'ArrowDown' ? 1 : -1;
        var nextIdx = (idx + delta + CONCERN_SPREADS.length) % CONCERN_SPREADS.length;
        concernTabs[nextIdx].focus();
        selectConcernSpread(nextIdx);
      }
    });
  });

  concernPills.forEach(function (pill, idx) {
    pill.addEventListener('click', function () {
      selectConcernSpread(idx);
    });
  });

  if (concernNextBtn) {
    concernNextBtn.addEventListener('click', function () {
      selectConcernSpread(currentConcernIndex + 1);
    });
  }

  /* Subtle pointer parallax on the center study frame (<= 5px, desktop only) */
  var concernFrame = shell.querySelector('.v4-concern-frame');
  if (concernFrame && concernImg && !prefersReducedMotion) {
    concernFrame.addEventListener('mousemove', function (ev) {
      var rect = concernFrame.getBoundingClientRect();
      var nx = (ev.clientX - rect.left) / rect.width - 0.5;
      var ny = (ev.clientY - rect.top) / rect.height - 0.5;
      concernImg.style.transform =
        'scale(1.025) translate3d(' +
        (nx * -5).toFixed(1) +
        'px, ' +
        (ny * -5).toFixed(1) +
        'px, 0)';
    });
    concernFrame.addEventListener('mouseleave', function () {
      concernImg.style.transform = 'none';
    });
  }

  /* --------------------------------------------------------------------------
   * 5. HORIZONTAL TREATMENT FOLIO RAIL (7px Drag Threshold + Prev/Next Counter)
   * -------------------------------------------------------------------------- */
  var folioRail = shell.querySelector('[data-v4-folio-rail]');
  var railPrev = shell.querySelector('[data-v4-rail-prev]');
  var railNext = shell.querySelector('[data-v4-rail-next]');
  var railCounter = shell.querySelector('[data-v4-rail-counter]');
  var folioCards = folioRail
    ? Array.prototype.slice.call(folioRail.querySelectorAll('.v4-folio-card'))
    : [];

  function updateRailCounter() {
    if (!folioRail || !railCounter || !folioCards.length) return;
    var cardWidth = folioCards[0].offsetWidth + 21;
    var index = Math.round(folioRail.scrollLeft / Math.max(cardWidth, 1)) + 1;
    if (index < 1) index = 1;
    if (index > folioCards.length) index = folioCards.length;
    var pad = index < 10 ? '0' + index : String(index);
    var totalPad =
      folioCards.length < 10 ? '0' + folioCards.length : String(folioCards.length);
    railCounter.textContent = pad + ' / ' + totalPad;
  }

  if (folioRail) {
    var isDown = false;
    var startX = 0;
    var startScroll = 0;
    var draggedBeyondThreshold = false;

    folioRail.addEventListener('mousedown', function (ev) {
      isDown = true;
      draggedBeyondThreshold = false;
      startX = ev.pageX;
      startScroll = folioRail.scrollLeft;
    });

    window.addEventListener('mousemove', function (ev) {
      if (!isDown) return;
      var dx = ev.pageX - startX;
      if (Math.abs(dx) > 7) {
        draggedBeyondThreshold = true;
        folioRail.classList.add('is-dragging');
        folioRail.scrollLeft = startScroll - dx;
      }
    });

    window.addEventListener('mouseup', function () {
      if (!isDown) return;
      isDown = false;
      setTimeout(function () {
        folioRail.classList.remove('is-dragging');
      }, 40);
    });

    folioRail.addEventListener(
      'click',
      function (ev) {
        if (draggedBeyondThreshold) {
          ev.preventDefault();
          ev.stopPropagation();
          draggedBeyondThreshold = false;
        }
      },
      true
    );

    folioRail.addEventListener('scroll', updateRailCounter, { passive: true });
  }

  if (railPrev && folioRail) {
    railPrev.addEventListener('click', function () {
      folioRail.scrollBy({
        left: -360,
        behavior: prefersReducedMotion ? 'auto' : 'smooth'
      });
    });
  }

  if (railNext && folioRail) {
    railNext.addEventListener('click', function () {
      folioRail.scrollBy({
        left: 360,
        behavior: prefersReducedMotion ? 'auto' : 'smooth'
      });
    });
  }
})();
