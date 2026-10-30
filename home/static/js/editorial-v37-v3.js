/**
 * AASTHA 2.0 — CREATIVE DIRECTOR'S BRIEF V3
 * PROJECT: SKIN, SEEN DIFFERENTLY
 * Interactive Runtime: Cover Lens Switcher, 3-Plane Protagonist Skin Index,
 * Edge-Peeking Next-Domain Stamp, Anatomical Callout Pins, Symptom Chips,
 * Marquee Controls, Provenance Spotlight, and Click-Safe Drag Exhibition.
 */
(function () {
  'use strict';

  var root = document.querySelector('[data-ssd-root]');
  if (!root) return;

  var reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  var prefersReducedMotion = reducedMotionQuery.matches;
  reducedMotionQuery.addEventListener('change', function (e) {
    prefersReducedMotion = e.matches;
  });

  /* ==========================================================================
     1. SCROLL PROGRESS, CHAPTER DOCK & WATERMARK DRIFT
     ========================================================================== */
  var progressEl = document.querySelector('[data-ssd-progress]');
  var watermarkEl = root.querySelector('[data-ssd-watermark]');
  var dockLinks = Array.prototype.slice.call(document.querySelectorAll('[data-ssd-dock-link]'));
  var chapterIds = ['ssd-cover', 'ssd-pulse', 'ssd-skin-index', 'ssd-exhibition', 'ssd-consult'];
  var chapterEls = chapterIds
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);

  var scrollTicking = false;
  function updateScrollChoreography() {
    scrollTicking = false;
    var scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
    var docHeight = Math.max(
      document.documentElement.scrollHeight - window.innerHeight,
      1
    );
    var progress = Math.min(Math.max(scrollTop / docHeight, 0), 1);
    root.style.setProperty('--ssd-progress', progress.toFixed(4));
    if (progressEl) {
      progressEl.style.setProperty('--ssd-progress', progress.toFixed(4));
    }

    if (watermarkEl && !prefersReducedMotion) {
      var shift = (progress - 0.25) * 90;
      watermarkEl.style.setProperty('--ssd-watermark-shift', shift.toFixed(1) + 'px');
    }

    var viewportCenter = scrollTop + window.innerHeight * 0.36;
    var activeChapterId = chapterIds[0];
    for (var i = 0; i < chapterEls.length; i++) {
      var el = chapterEls[i];
      if (el.offsetTop <= viewportCenter) {
        activeChapterId = el.id;
      }
    }
    dockLinks.forEach(function (link) {
      var target = link.getAttribute('data-ssd-dock-link');
      if (target === activeChapterId) {
        link.classList.add('is-active');
      } else {
        link.classList.remove('is-active');
      }
    });
  }

  window.addEventListener('scroll', function () {
    if (!scrollTicking) {
      scrollTicking = true;
      window.requestAnimationFrame(updateScrollChoreography);
    }
  }, { passive: true });
  updateScrollChoreography();

  /* ==========================================================================
     2. EXPERIENCE 01 — COVER PROTAGONIST STAGE & CLINICAL LENS SWITCHER
     ========================================================================== */
  var coverSection = root.querySelector('.ssd-cover');
  var lensButtons = Array.prototype.slice.call(root.querySelectorAll('[data-ssd-lens-btn]'));
  var lensImg = root.querySelector('[data-ssd-lens-img]');
  var lensTag = root.querySelector('[data-ssd-lens-tag]');
  var lensNote = root.querySelector('[data-ssd-lens-note]');
  var lensLink = root.querySelector('[data-ssd-lens-link]');
  var coverWord = root.querySelector('[data-ssd-cover-word]');
  var protagonistWrap = root.querySelector('[data-ssd-protagonist]');

  function activateCoverLens(btn) {
    if (!btn || !coverSection) return;
    var lensKey = btn.getAttribute('data-ssd-lens-btn');
    coverSection.setAttribute('data-cover-lens', lensKey);

    lensButtons.forEach(function (b) {
      var isMatch = b === btn;
      b.classList.toggle('is-active', isMatch);
      b.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });

    var newImg = btn.getAttribute('data-lens-img');
    var newTag = btn.getAttribute('data-lens-tag');
    var newNote = btn.getAttribute('data-lens-note');
    var newHref = btn.getAttribute('data-lens-href');
    var newWord = btn.getAttribute('data-lens-word');

    if (lensImg && newImg) {
      lensImg.src = newImg;
    }
    if (lensTag && newTag) {
      lensTag.textContent = newTag;
    }
    if (lensNote && newNote) {
      lensNote.textContent = newNote;
    }
    if (lensLink && newHref) {
      lensLink.setAttribute('href', newHref);
    }
    if (coverWord && newWord) {
      coverWord.textContent = newWord;
    }
  }

  lensButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activateCoverLens(btn);
    });
  });

  if (protagonistWrap) {
    protagonistWrap.addEventListener('pointermove', function (e) {
      if (prefersReducedMotion) return;
      var rect = protagonistWrap.getBoundingClientRect();
      var relX = (e.clientX - rect.left) / Math.max(rect.width, 1) - 0.5;
      var relY = (e.clientY - rect.top) / Math.max(rect.height, 1) - 0.5;
      protagonistWrap.style.setProperty('--ssd-tilt-x', (relX * 10).toFixed(2) + 'px');
      protagonistWrap.style.setProperty('--ssd-tilt-y', (relY * 8).toFixed(2) + 'px');
    });
    protagonistWrap.addEventListener('pointerleave', function () {
      protagonistWrap.style.setProperty('--ssd-tilt-x', '0px');
      protagonistWrap.style.setProperty('--ssd-tilt-y', '0px');
    });
  }

  /* ==========================================================================
     3. EXPERIENCE 02 — MARQUEE PAUSE/RESUME, PROVENANCE SPOTLIGHT & COUNT-UP
     ========================================================================== */
  var marqueeShell = root.querySelector('[data-ssd-marquee]');
  var marqueeToggle = root.querySelector('[data-ssd-marquee-toggle]');

  if (marqueeToggle && marqueeShell) {
    marqueeToggle.addEventListener('click', function () {
      var isPaused = marqueeShell.classList.toggle('is-paused');
      marqueeToggle.setAttribute('aria-pressed', isPaused ? 'true' : 'false');
      marqueeToggle.textContent = isPaused ? 'Resume' : 'Pause';
    });
  }

  var spotlightCells = Array.prototype.slice.call(root.querySelectorAll('[data-ssd-spotlight]'));
  spotlightCells.forEach(function (cell) {
    cell.addEventListener('pointermove', function (e) {
      var rect = cell.getBoundingClientRect();
      cell.style.setProperty('--spot-x', (e.clientX - rect.left).toFixed(0) + 'px');
      cell.style.setProperty('--spot-y', (e.clientY - rect.top).toFixed(0) + 'px');
    });
  });

  var countElements = Array.prototype.slice.call(root.querySelectorAll('[data-ssd-count]'));
  var countAnimated = false;
  function runCountUp() {
    if (countAnimated) return;
    countAnimated = true;
    countElements.forEach(function (el) {
      var target = parseInt(el.getAttribute('data-ssd-count'), 10);
      var suffix = el.getAttribute('data-ssd-suffix') || '';
      if (isNaN(target)) return;
      if (prefersReducedMotion) {
        el.textContent = (target < 10 ? '0' + target : target.toString()) + suffix;
        return;
      }
      var startTime = performance.now();
      var duration = 750;
      function step(now) {
        var t = Math.min((now - startTime) / duration, 1);
        var eased = 1 - Math.pow(1 - t, 3);
        var current = Math.round(target * eased);
        el.textContent = (target < 10 ? '0' + current : current.toString()) + suffix;
        if (t < 1) {
          window.requestAnimationFrame(step);
        }
      }
      window.requestAnimationFrame(step);
    });
  }

  var pulseSection = document.getElementById('ssd-pulse');
  if (pulseSection && 'IntersectionObserver' in window) {
    var pulseObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          runCountUp();
          pulseObserver.disconnect();
        }
      });
    }, { threshold: 0.25 });
    pulseObserver.observe(pulseSection);
  } else {
    runCountUp();
  }

  /* ==========================================================================
     4. EXPERIENCE 03 — THE SKIN INDEX (NIRO-INSPIRED 3-PLANE PROTAGONIST STAGE)
     ========================================================================== */
  var indexWorld = root.querySelector('.ssd-index-world');
  var concernRows = Array.prototype.slice.call(root.querySelectorAll('[data-ssd-concern]'));
  var ribbonTabs = Array.prototype.slice.call(root.querySelectorAll('[data-ssd-ribbon]'));
  var protagonistStage = root.querySelector('.ssd-protagonist-stage');

  var stageFolio = root.querySelector('[data-ssd-stage-folio]');
  var stageWord = root.querySelector('[data-ssd-stage-word]');
  var stageImg = root.querySelector('[data-ssd-stage-img]');
  var stagePull = root.querySelector('[data-ssd-stage-pull]');
  var stageSummary = root.querySelector('[data-ssd-stage-summary]');
  var stageLink = root.querySelector('[data-ssd-stage-link]');
  var stageLinkLabel = root.querySelector('[data-ssd-stage-link-label]');
  var nextStampBtn = root.querySelector('[data-ssd-next-stamp]');
  var nextLabelEl = root.querySelector('[data-ssd-next-label]');

  var pin1Btn = root.querySelector('[data-ssd-pin="1"]');
  var pin2Btn = root.querySelector('[data-ssd-pin="2"]');
  var pin1TitleEl = root.querySelector('[data-ssd-pin1-label]');
  var pin2TitleEl = root.querySelector('[data-ssd-pin2-label]');
  var pinTextEl = root.querySelector('[data-ssd-pin-text]');

  var chipBtns = Array.prototype.slice.call(root.querySelectorAll('[data-ssd-chip]'));
  var chipNoteEl = root.querySelector('[data-ssd-chip-note]');

  var currentRowEl = concernRows[0] || null;
  var hoverTimer = null;

  function applyPinState(pinIndex, rowEl) {
    var activeRow = rowEl || currentRowEl;
    if (!activeRow) return;
    var isPin1 = pinIndex === 1;
    if (pin1Btn) {
      pin1Btn.classList.toggle('is-active', isPin1);
      pin1Btn.setAttribute('aria-expanded', isPin1 ? 'true' : 'false');
    }
    if (pin2Btn) {
      pin2Btn.classList.toggle('is-active', !isPin1);
      pin2Btn.setAttribute('aria-expanded', !isPin1 ? 'true' : 'false');
    }
    if (pinTextEl) {
      var detail = activeRow.getAttribute(isPin1 ? 'data-pin1-detail' : 'data-pin2-detail');
      if (detail) pinTextEl.textContent = detail;
    }
  }

  function applyChipState(chipIndex, rowEl) {
    var activeRow = rowEl || currentRowEl;
    if (!activeRow) return;
    chipBtns.forEach(function (btn, idx) {
      var isMatch = idx + 1 === chipIndex;
      btn.classList.toggle('is-selected', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });
    var noteAttr = 'data-chip' + chipIndex + '-note';
    var hrefAttr = 'data-chip' + chipIndex + '-href';
    var note = activeRow.getAttribute(noteAttr);
    var href = activeRow.getAttribute(hrefAttr) || activeRow.getAttribute('data-route-href');
    if (chipNoteEl && note) {
      chipNoteEl.textContent = note;
    }
    if (stageLink && href) {
      stageLink.setAttribute('href', href);
    }
  }

  function selectConcernBySlug(slug, options) {
    var opts = options || {};
    var targetRow = null;
    var targetIndex = 0;
    for (var i = 0; i < concernRows.length; i++) {
      if (concernRows[i].getAttribute('data-ssd-concern') === slug) {
        targetRow = concernRows[i];
        targetIndex = i;
        break;
      }
    }
    if (!targetRow || !indexWorld) return;
    currentRowEl = targetRow;

    // 1. Shift full-bleed color world (including Nocturne mode for 05 Laser)
    indexWorld.setAttribute('data-active-concern', slug);

    // 2. Sync desktop rows & mobile ribbon
    concernRows.forEach(function (row) {
      var match = row === targetRow;
      row.classList.toggle('is-active', match);
      row.setAttribute('aria-selected', match ? 'true' : 'false');
    });
    ribbonTabs.forEach(function (tab) {
      var match = tab.getAttribute('data-ssd-ribbon') === slug;
      tab.classList.toggle('is-active', match);
      tab.setAttribute('aria-selected', match ? 'true' : 'false');
    });

    if (opts.focusRow) {
      targetRow.focus();
    }

    // 3. Stage crossfade + content update
    if (protagonistStage && !prefersReducedMotion) {
      protagonistStage.classList.add('is-switching');
      window.setTimeout(function () {
        protagonistStage.classList.remove('is-switching');
      }, 140);
    }

    var folio = targetRow.getAttribute('data-folio');
    var giantWord = targetRow.getAttribute('data-giant-word');
    var pull = targetRow.getAttribute('data-pull');
    var summary = targetRow.getAttribute('data-summary');
    var img = targetRow.getAttribute('data-img');
    var imgAlt = targetRow.getAttribute('data-img-alt');
    var routeLabel = targetRow.getAttribute('data-route-label');
    var nextLabel = targetRow.getAttribute('data-next-label');

    if (stageFolio && folio) stageFolio.textContent = folio;
    if (stageWord && giantWord) stageWord.textContent = giantWord;
    if (stagePull && pull) stagePull.textContent = pull;
    if (stageSummary && summary) stageSummary.textContent = summary;
    if (stageLinkLabel && routeLabel) stageLinkLabel.textContent = routeLabel;
    if (nextLabelEl && nextLabel) nextLabelEl.textContent = nextLabel;
    if (stageImg && img) {
      stageImg.src = img;
      if (imgAlt) stageImg.alt = imgAlt;
    }

    // Update Pin labels & default to Pin 1
    var p1Text = targetRow.getAttribute('data-pin1-label');
    var p2Text = targetRow.getAttribute('data-pin2-label');
    if (pin1TitleEl && p1Text) pin1TitleEl.textContent = p1Text;
    if (pin2TitleEl && p2Text) pin2TitleEl.textContent = p2Text;
    applyPinState(1, targetRow);

    // Update Chip labels & default to Chip 1
    chipBtns.forEach(function (btn, idx) {
      var label = targetRow.getAttribute('data-chip' + (idx + 1) + '-label');
      if (label) btn.textContent = label;
    });
    applyChipState(1, targetRow);
  }

  concernRows.forEach(function (row, idx) {
    var slug = row.getAttribute('data-ssd-concern');

    row.addEventListener('pointerenter', function (e) {
      if (e.pointerType === 'touch') return;
      window.clearTimeout(hoverTimer);
      hoverTimer = window.setTimeout(function () {
        selectConcernBySlug(slug);
      }, 140);
    });

    row.addEventListener('pointerleave', function () {
      window.clearTimeout(hoverTimer);
    });

    row.addEventListener('click', function () {
      window.clearTimeout(hoverTimer);
      selectConcernBySlug(slug);
    });

    row.addEventListener('keydown', function (e) {
      var nextIdx = null;
      if (e.key === 'ArrowDown' || e.key === 'ArrowRight') {
        nextIdx = (idx + 1) % concernRows.length;
      } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') {
        nextIdx = (idx - 1 + concernRows.length) % concernRows.length;
      } else if (e.key === 'Home') {
        nextIdx = 0;
      } else if (e.key === 'End') {
        nextIdx = concernRows.length - 1;
      }
      if (nextIdx !== null) {
        e.preventDefault();
        var nextSlug = concernRows[nextIdx].getAttribute('data-ssd-concern');
        selectConcernBySlug(nextSlug, { focusRow: true });
      }
    });
  });

  ribbonTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var slug = tab.getAttribute('data-ssd-ribbon');
      selectConcernBySlug(slug);
    });
  });

  if (nextStampBtn) {
    nextStampBtn.addEventListener('click', function () {
      if (!currentRowEl || !concernRows.length) return;
      var curIdx = concernRows.indexOf(currentRowEl);
      var nextIdx = (curIdx + 1) % concernRows.length;
      var nextSlug = concernRows[nextIdx].getAttribute('data-ssd-concern');
      selectConcernBySlug(nextSlug);
    });
  }

  if (pin1Btn) {
    pin1Btn.addEventListener('click', function () { applyPinState(1); });
  }
  if (pin2Btn) {
    pin2Btn.addEventListener('click', function () { applyPinState(2); });
  }

  chipBtns.forEach(function (btn, idx) {
    btn.addEventListener('click', function () {
      applyChipState(idx + 1);
    });
  });

  /* ==========================================================================
     5. EXPERIENCE 04 LEAD-IN — CLICK-SAFE DRAGGABLE TREATMENT EXHIBITION
     ========================================================================== */
  var dragRail = root.querySelector('[data-ssd-drag-rail]');
  var prevRailBtn = root.querySelector('[data-ssd-rail-prev]');
  var nextRailBtn = root.querySelector('[data-ssd-rail-next]');
  var railCounter = root.querySelector('[data-ssd-rail-counter]');

  if (dragRail) {
    var plates = Array.prototype.slice.call(dragRail.querySelectorAll('.ssd-folio'));
    var isDown = false;
    var isDragging = false;
    var suppressClick = false;
    var startX = 0;
    var startScrollLeft = 0;

    function updateRailCounter() {
      if (!railCounter || !plates.length) return;
      var maxScroll = Math.max(dragRail.scrollWidth - dragRail.clientWidth, 1);
      var ratio = Math.min(Math.max(dragRail.scrollLeft / maxScroll, 0), 1);
      var currentIdx = Math.min(
        plates.length,
        Math.max(1, Math.round(ratio * (plates.length - 1)) + 1)
      );
      var currentStr = currentIdx.toString().padStart(2, '0');
      var totalStr = plates.length.toString().padStart(2, '0');
      railCounter.textContent = currentStr + ' / ' + totalStr;
    }

    dragRail.addEventListener('scroll', updateRailCounter, { passive: true });
    updateRailCounter();

    dragRail.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'touch' || e.button !== 0) return;
      isDown = true;
      isDragging = false;
      startX = e.clientX;
      startScrollLeft = dragRail.scrollLeft;
    });

    dragRail.addEventListener('pointermove', function (e) {
      if (!isDown) return;
      var dx = e.clientX - startX;
      if (!isDragging && Math.abs(dx) > 7) {
        isDragging = true;
        suppressClick = true;
        dragRail.classList.add('is-dragging');
        try {
          dragRail.setPointerCapture(e.pointerId);
        } catch (err) {
          // Ignore pointer capture errors
        }
      }
      if (isDragging) {
        e.preventDefault();
        dragRail.scrollLeft = startScrollLeft - dx * 1.15;
      }
    });

    function finishDrag(e) {
      if (!isDown) return;
      isDown = false;
      if (isDragging) {
        isDragging = false;
        dragRail.classList.remove('is-dragging');
        try {
          dragRail.releasePointerCapture(e.pointerId);
        } catch (err) {
          // Ignore
        }
        window.setTimeout(function () {
          suppressClick = false;
        }, 60);
      }
    }

    dragRail.addEventListener('pointerup', finishDrag);
    dragRail.addEventListener('pointercancel', finishDrag);

    dragRail.addEventListener('click', function (e) {
      if (suppressClick) {
        e.preventDefault();
        e.stopPropagation();
        suppressClick = false;
      }
    }, true);

    function scrollByPlate(direction) {
      var step = 360;
      if (plates[0]) {
        step = plates[0].getBoundingClientRect().width + 20;
      }
      dragRail.scrollBy({
        left: direction * step,
        behavior: prefersReducedMotion ? 'auto' : 'smooth'
      });
    }

    if (prevRailBtn) {
      prevRailBtn.addEventListener('click', function () { scrollByPlate(-1); });
    }
    if (nextRailBtn) {
      nextRailBtn.addEventListener('click', function () { scrollByPlate(1); });
    }
  }
})();
