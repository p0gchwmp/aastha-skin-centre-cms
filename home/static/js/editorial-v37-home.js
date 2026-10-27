(() => {
  if (!document.documentElement.classList.contains("editorial-v37")) return;
  const root = document.querySelector(".v37-home");
  if (!root) return;

  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Concept v2's two-set strip, progressively enhanced from one semantic list.
     CSS owns the transform loop; JS only manages user/lifecycle pause states. */
  const marquee = root.querySelector("[data-v37-marquee]");
  if (marquee && !marquee.dataset.v37MarqueeReady) {
    const track = marquee.querySelector(".marquee-track");
    const set = track?.querySelector(".marquee-set");
    const toggle = marquee.querySelector("[data-v37-marquee-toggle]");
    if (set && toggle && "IntersectionObserver" in window) {
      marquee.dataset.v37MarqueeReady = "true";
      const duplicate = set.cloneNode(true);
      duplicate.setAttribute("aria-hidden", "true");
      duplicate.setAttribute("inert", "");
      track.appendChild(duplicate);
      const preference = matchMedia("(prefers-reduced-motion: reduce)");
      let inView = false;
      let paused = false;
      const update = () => {
        marquee.classList.toggle("is-running", inView && !document.hidden && !paused && !preference.matches);
        toggle.textContent = paused ? "Resume" : "Pause";
        toggle.setAttribute("aria-label", `${paused ? "Resume" : "Pause"} service marquee`);
      };
      toggle.hidden = false;
      marquee.classList.add("is-enhanced");
      toggle.addEventListener("click", () => { paused = !paused; update(); });
      preference.addEventListener("change", update);
      document.addEventListener("visibilitychange", update);
      new IntersectionObserver(([entry]) => {
        inView = entry.isIntersecting;
        update();
      }).observe(marquee);
      update();
    }
  }

  const notifyMotion = (target, kind = "content") => {
    if (!target || reducedMotion) return;
    window.dispatchEvent(new CustomEvent("aastha:v37-motion", {
      detail: { target, kind },
    }));
  };

  /* Concern explorer: accessible navigation only, never diagnosis. */
  const explorer = root.querySelector("[data-v37-concern-explorer]");
  if (explorer) {
    const tablist = explorer.querySelector("[role=tablist]");
    const tabs = [...explorer.querySelectorAll("[data-v37-concern]")];
    const stage = explorer.querySelector(".v37-concern-stage");
    const title = explorer.querySelector("[data-v37-concern-title]");
    const copy = explorer.querySelector("[data-v37-concern-copy]");
    const link = explorer.querySelector("[data-v37-concern-link]");

    tablist?.setAttribute("aria-orientation", "vertical");
    if (stage) {
      stage.id ||= "v37-concern-panel";
      stage.setAttribute("role", "tabpanel");
      stage.setAttribute("aria-live", "polite");
      stage.setAttribute("aria-atomic", "true");
    }

    let selectedIndex = -1;
    let touchStart = null;
    let touchSwipe = false;

    const selectConcern = (tab, { focus = false, announce = true } = {}) => {
      if (!tab) return;
      const nextIndex = tabs.indexOf(tab);
      const changed = selectedIndex >= 0 && nextIndex !== selectedIndex;
      const direction = nextIndex >= selectedIndex ? "forward" : "backward";
      tabs.forEach((item, index) => {
        item.id ||= `v37-concern-tab-${index + 1}`;
        item.setAttribute("role", "tab");
        item.setAttribute("aria-selected", String(item === tab));
        item.setAttribute("tabindex", item === tab ? "0" : "-1");
        if (stage) item.setAttribute("aria-controls", stage.id);
      });
      if (stage && tab?.id) stage.setAttribute("aria-labelledby", tab.id);
      if (title) title.textContent = tab.dataset.title || "Explore care";
      if (copy) copy.textContent = tab.dataset.copy || "";
      if (link) {
        link.href = tab.dataset.href || "/conditions/";
        link.setAttribute("aria-label", `Explore ${tab.dataset.title || "this concern"}`);
      }
      if (stage) {
        stage.dataset.v37ConcernState = tab.dataset.title || "care";
        stage.dataset.v37ConcernIndex = String(Math.max(nextIndex, 0));
        if (changed) stage.dataset.v37ConcernDirection = direction;
      }
      selectedIndex = nextIndex;
      if (announce && changed) notifyMotion(stage, "swap");
      if (focus) tab.focus({ preventScroll: true });
    };

    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => selectConcern(tab));
      tab.addEventListener("keydown", (event) => {
        const keys = ["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp", "Home", "End"];
        if (!keys.includes(event.key)) return;
        event.preventDefault();
        let next = index;
        if (event.key === "ArrowRight" || event.key === "ArrowDown") next = (index + 1) % tabs.length;
        if (event.key === "ArrowLeft" || event.key === "ArrowUp") next = (index - 1 + tabs.length) % tabs.length;
        if (event.key === "Home") next = 0;
        if (event.key === "End") next = tabs.length - 1;
        selectConcern(tabs[next], { focus: true });
      });
    });

    /* A horizontal swipe changes the same state as a tab click without hijacking vertical scroll. */
    if (stage && tabs.length > 1) {
      stage.addEventListener("touchstart", (event) => {
        const touch = event.changedTouches[0];
        if (!touch) return;
        touchStart = { x: touch.clientX, y: touch.clientY };
        touchSwipe = false;
      }, { passive: true });
      stage.addEventListener("touchend", (event) => {
        const touch = event.changedTouches[0];
        if (!touch || !touchStart) return;
        const deltaX = touch.clientX - touchStart.x;
        const deltaY = touch.clientY - touchStart.y;
        touchStart = null;
        if (Math.abs(deltaX) < 36 || Math.abs(deltaX) <= Math.abs(deltaY)) return;
        const next = (selectedIndex + (deltaX < 0 ? 1 : -1) + tabs.length) % tabs.length;
        touchSwipe = true;
        selectConcern(tabs[next]);
      }, { passive: true });
      stage.addEventListener("click", (event) => {
        if (!touchSwipe) return;
        event.preventDefault();
        touchSwipe = false;
      }, true);
    }

    const initial = tabs.find((tab) => tab.getAttribute("aria-selected") === "true") || tabs[0];
    if (initial) selectConcern(initial, { announce: false });
  }

  /* Route finder: area-specific educational navigation, never diagnosis. */
  const finder = root.querySelector("[data-v37-route-finder]");
  if (finder) {
    const areaChoices = [...finder.querySelectorAll('[data-v37-route-choice][data-group="area"]')];
    const concernFieldset = [...finder.querySelectorAll("fieldset")][1];
    const concernHost = concernFieldset?.querySelector("div");
    const title = finder.querySelector("[data-v37-route-title]");
    const copy = finder.querySelector("[data-v37-route-copy]");
    const link = finder.querySelector("[data-v37-route-link]");
    const routeResult = finder.querySelector(".v37-route-result");
    routeResult?.setAttribute("aria-live", "polite");
    routeResult?.setAttribute("aria-atomic", "true");
    const state = { area: "face", concern: "" };

    const optionsByArea = {
      face: [
        { value: "breakouts", label: "Breakouts", title: "Acne & breakouts", copy: "Explore active acne, recurring breakouts, marks and scar pathways.", href: "/treatments/acne-treatment/" },
        { value: "pigmentation", label: "Pigmentation", title: "Pigmentation & uneven tone", copy: "Explore melasma, post-inflammatory pigmentation, freckles and related facial colour changes.", href: "/treatments/pigmentation-treatment/" },
        { value: "redness", label: "Redness", title: "Redness or irritation", copy: "Persistent facial redness and irritation can have different causes. Start with medical dermatology information.", href: "/conditions/" },
        { value: "ageing", label: "Skin ageing", title: "Skin quality & ageing", copy: "Explore information on texture, hydration, fine lines, volume and firmness before deciding on a procedure.", href: "/treatments/" },
        { value: "unwanted-hair", label: "Unwanted hair", title: "Unwanted facial hair", copy: "Explore dermatologist-guided laser hair reduction by skin type, hair thickness and treatment area.", href: "/treatments/laser-hair-reduction/" }
      ],
      scalp: [
        { value: "hair-fall", label: "Hair fall", title: "Hair fall & thinning", copy: "Explore shedding, thinning, alopecia patterns and scalp assessment before treatment selection.", href: "/treatments/hair-fall-treatment/" },
        { value: "flaking-itch", label: "Flaking & itch", title: "Flaking, itch or dandruff", copy: "Explore scalp flaking and dermatitis information before choosing treatment.", href: "/treatments/seborrheic-dermatitis-dandruff/" },
        { value: "smooth-patches", label: "Smooth patches", title: "Smooth patches of hair loss", copy: "Patchy hair loss has several possible causes. Start with the alopecia areata guide and dermatologist-led assessment pathway.", href: "/treatments/alopecia-areata-treatment/" },
        { value: "scalp-bumps", label: "Scalp bumps", title: "Scalp bumps or inflammation", copy: "Scalp bumps can have several causes. Start with medical dermatology information rather than a procedure.", href: "/conditions/" }
      ],
      body: [
        { value: "rash-infection", label: "Rash / infection", title: "Rash, itching or infection", copy: "Explore eczema, allergy, fungal infection and other medical skin pathways.", href: "/conditions/" },
        { value: "body-acne", label: "Body acne", title: "Body acne & breakouts", copy: "Explore acne information and discuss body-site treatment during assessment.", href: "/treatments/acne-treatment/" },
        { value: "dark-patches", label: "Dark patches", title: "Dark patches & pigmentation", copy: "Explore pigmentation information and discuss the exact site, trigger and skin type during consultation.", href: "/treatments/pigmentation-treatment/" },
        { value: "unwanted-hair", label: "Unwanted hair", title: "Unwanted body hair", copy: "Explore dermatologist-guided laser hair reduction by skin type, hair thickness and treatment area.", href: "/treatments/laser-hair-reduction/" },
        { value: "growth-lump", label: "Growth / lump", title: "Skin growth or lump", copy: "A changing, painful, bleeding or persistent growth should be assessed before any removal pathway is chosen.", href: "/treatments/wart-mole-skin-tag-removal/" }
      ]
    };

    const renderRoute = () => {
      const options = optionsByArea[state.area] || optionsByArea.face;
      const result = options.find((item) => item.value === state.concern) || options[0];
      if (!result) return;
      state.concern = result.value;
      if (title) title.textContent = result.title;
      if (copy) copy.textContent = result.copy;
      if (link) link.href = result.href;
      notifyMotion(routeResult, "swap");
    };

    const renderConcerns = () => {
      if (!concernHost) return;
      const options = optionsByArea[state.area] || optionsByArea.face;
      if (!options.some((item) => item.value === state.concern)) {
        state.concern = options[0]?.value || "";
      }
      concernHost.replaceChildren(...options.map((item) => {
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.v37RouteChoice = "";
        button.dataset.group = "concern";
        button.dataset.value = item.value;
        button.setAttribute("aria-pressed", String(item.value === state.concern));
        button.textContent = item.label;
        button.addEventListener("click", () => {
          state.concern = item.value;
          [...concernHost.querySelectorAll("button")].forEach((choice) => {
            choice.setAttribute("aria-pressed", String(choice === button));
          });
          renderRoute();
        });
        return button;
      }));
      renderRoute();
    };

    areaChoices.forEach((button) => button.addEventListener("click", () => {
      state.area = button.dataset.value || "face";
      areaChoices.forEach((choice) => {
        choice.setAttribute("aria-pressed", String(choice === button));
      });
      state.concern = "";
      renderConcerns();
    }));

    renderConcerns();
  }

  /* Mouse/touch-friendly horizontal treatment rail. */
  const rail = root.querySelector("[data-v37-drag-rail]");
  if (rail) {
    const cards = [...rail.children].filter((node) => node.matches?.("a"));
    if (rail.tabIndex < 0) rail.tabIndex = 0;
    rail.setAttribute("role", "region");
    rail.setAttribute("aria-label", "Treatment library");
    const controls = document.createElement("div");
    controls.className = "v37-actions v37-rail-controls";
    controls.setAttribute("aria-label", "Treatment library navigation");
    controls.innerHTML = `
      <button type="button" class="button button-secondary" data-v37-rail-prev aria-label="Previous treatment">← Previous</button>
      <span class="v37-kicker" data-v37-rail-counter aria-live="polite">1 / ${Math.max(cards.length, 1)}</span>
      <button type="button" class="button button-secondary" data-v37-rail-next aria-label="Next treatment">Next →</button>`;
    rail.insertAdjacentElement("afterend", controls);

    const previous = controls.querySelector("[data-v37-rail-prev]");
    const next = controls.querySelector("[data-v37-rail-next]");
    const counter = controls.querySelector("[data-v37-rail-counter]");

    const cardLeft = (card) => (
      rail.scrollLeft + card.getBoundingClientRect().left - rail.getBoundingClientRect().left
    );
    const currentIndex = () => {
      if (!cards.length) return 0;
      let best = 0;
      let distance = Infinity;
      cards.forEach((card, index) => {
        const delta = Math.abs(card.getBoundingClientRect().left - rail.getBoundingClientRect().left);
        if (delta < distance) {
          best = index;
          distance = delta;
        }
      });
      return best;
    };
    const updateRailControls = () => {
      const index = currentIndex();
      if (counter) counter.textContent = `${Math.min(index + 1, Math.max(cards.length, 1))} / ${Math.max(cards.length, 1)}`;
      if (previous) previous.disabled = index <= 0;
      if (next) next.disabled = index >= cards.length - 1;
    };
    const moveRail = (direction) => {
      if (!cards.length) return;
      const target = Math.max(0, Math.min(cards.length - 1, currentIndex() + direction));
      rail.scrollTo({ left: cardLeft(cards[target]), behavior: reducedMotion ? "auto" : "smooth" });
    };

    const moveRailTo = (index) => {
      if (!cards.length) return;
      const target = Math.max(0, Math.min(cards.length - 1, index));
      rail.scrollTo({ left: cardLeft(cards[target]), behavior: reducedMotion ? "auto" : "smooth" });
    };

    rail.addEventListener("keydown", (event) => {
      const index = currentIndex();
      if (event.key === "ArrowRight") {
        event.preventDefault();
        moveRail(1);
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        moveRail(-1);
      } else if (event.key === "Home") {
        event.preventDefault();
        moveRailTo(0);
      } else if (event.key === "End") {
        event.preventDefault();
        moveRailTo(cards.length - 1);
      }
    });

    previous?.addEventListener("click", () => moveRail(-1));
    next?.addEventListener("click", () => moveRail(1));
    let railFrame = 0;
    rail.addEventListener("scroll", () => {
      if (railFrame) return;
      railFrame = requestAnimationFrame(() => {
        railFrame = 0;
        updateRailControls();
      });
    }, { passive: true });
    window.addEventListener("resize", updateRailControls, { passive: true });
    updateRailControls();

    let active = false;
    let startX = 0;
    let startScroll = 0;
    let moved = false;

    rail.addEventListener("pointerdown", (event) => {
      if (event.pointerType === "touch") return;
      active = true;
      moved = false;
      startX = event.clientX;
      startScroll = rail.scrollLeft;
      rail.setPointerCapture?.(event.pointerId);
      rail.classList.add("is-dragging");
    });
    rail.addEventListener("pointermove", (event) => {
      if (!active) return;
      const distance = event.clientX - startX;
      if (Math.abs(distance) > 5) moved = true;
      rail.scrollLeft = startScroll - distance;
    });
    const endDrag = (event) => {
      if (!active) return;
      active = false;
      rail.releasePointerCapture?.(event.pointerId);
      rail.classList.remove("is-dragging");
    };
    rail.addEventListener("pointerup", endDrag);
    rail.addEventListener("pointercancel", endDrag);
    rail.addEventListener("click", (event) => {
      if (moved) {
        event.preventDefault();
        moved = false;
      }
    }, true);
  }

  /* Care-process navigation: buttons scroll to chapters and follow a focused reading choreography. */
  const processStage = root.querySelector("#approach .process-stage");
  if (processStage) {
    const buttons = [...processStage.querySelectorAll(".process-nav button")];
    const chapters = [...processStage.querySelectorAll(".process-chapter")];
    const processContent = processStage.querySelector(".process-content");
    const progressTrack = document.createElement("div");
    const progressFill = document.createElement("span");
    let activeIndex = -1;
    let storyFrame = 0;

    /* A quiet progress line makes the five-step story legible without pinning or hijacking scroll. */
    processStage.style.position = "relative";
    progressTrack.className = "v37-process-progress";
    progressTrack.setAttribute("aria-hidden", "true");
    progressFill.className = "v37-process-progress-fill";
    Object.assign(progressTrack.style, {
      position: "absolute",
      inset: "0 0 auto",
      height: "3px",
      overflow: "hidden",
      background: "var(--v37-line)",
      pointerEvents: "none",
      zIndex: "1",
    });
    Object.assign(progressFill.style, {
      display: "block",
      width: "100%",
      height: "100%",
      background: "var(--v37-wine)",
      transform: "scaleX(0)",
      transformOrigin: "left center",
    });
    progressTrack.append(progressFill);
    processStage.prepend(progressTrack);

    const activate = (index) => {
      const nextIndex = Math.max(0, Math.min(index, Math.max(buttons.length, chapters.length) - 1));
      const changed = activeIndex >= 0 && activeIndex !== nextIndex;
      buttons.forEach((button, buttonIndex) => {
        const active = buttonIndex === nextIndex;
        button.classList.toggle("is-active", active);
        if (active) button.setAttribute("aria-current", "step");
        else button.removeAttribute("aria-current");
        if (chapters[buttonIndex]?.id) button.setAttribute("aria-controls", chapters[buttonIndex].id);
      });
      chapters.forEach((chapter, chapterIndex) => {
        chapter.dataset.v37ProcessState = chapterIndex === nextIndex ? "active" : "inactive";
      });
      if (changed) notifyMotion(chapters[nextIndex], "swap");
      activeIndex = nextIndex;
    };

    chapters.forEach((chapter, index) => {
      chapter.id ||= `v37-process-chapter-${index + 1}`;
      const heading = chapter.querySelector("h3");
      if (heading) {
        heading.id ||= `v37-process-heading-${index + 1}`;
        chapter.setAttribute("aria-labelledby", heading.id);
      }
    });

    buttons.forEach((button, index) => {
      button.addEventListener("click", () => {
        const chapter = chapters[index];
        if (!chapter) return;
        activate(index);
        chapter.scrollIntoView({
          behavior: reducedMotion ? "auto" : "smooth",
          block: "center",
        });
      });
    });

    if ("IntersectionObserver" in window && chapters.length) {
      const ratios = new Map();
      const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => ratios.set(entry.target, entry.intersectionRatio));
        let bestIndex = 0;
        let bestRatio = -1;
        chapters.forEach((chapter, index) => {
          const ratio = ratios.get(chapter) || 0;
          if (ratio > bestRatio) {
            bestRatio = ratio;
            bestIndex = index;
          }
        });
        if (bestRatio > 0) activate(bestIndex);
      }, {
        rootMargin: "-20% 0px -42% 0px",
        threshold: [0, 0.2, 0.4, 0.6, 0.8],
      });
      chapters.forEach((chapter) => observer.observe(chapter));
    }

    const clamp = (value, minimum = 0, maximum = 1) => Math.min(maximum, Math.max(minimum, value));
    const updateStoryProgress = () => {
      storyFrame = 0;
      const contentRect = (processContent || processStage).getBoundingClientRect();
      const focusY = window.innerHeight * 0.46;
      const progress = clamp((focusY - contentRect.top) / Math.max(contentRect.height, 1));
      progressFill.style.transform = `scaleX(${progress})`;
      processStage.dataset.v37ProcessProgress = progress.toFixed(3);

      let closestIndex = activeIndex < 0 ? 0 : activeIndex;
      let closestDistance = Infinity;
      chapters.forEach((chapter, index) => {
        const rect = chapter.getBoundingClientRect();
        const center = rect.top + (rect.height / 2);
        const visible = rect.bottom > 0 && rect.top < window.innerHeight;
        if (visible && Math.abs(center - focusY) < closestDistance) {
          closestDistance = Math.abs(center - focusY);
          closestIndex = index;
        }

        if (!reducedMotion) {
          const focus = clamp(1 - Math.abs(center - focusY) / Math.max(window.innerHeight * 0.8, 1));
          const drift = (1 - focus) * 12;
          const heading = chapter.querySelector("h3");
          const copy = chapter.querySelector("p");
          if (heading) heading.style.transform = `translate3d(0, ${drift.toFixed(2)}px, 0)`;
          if (copy) copy.style.transform = `translate3d(0, ${(drift * 0.45).toFixed(2)}px, 0)`;
        }
      });
      if (closestDistance < Infinity && closestIndex !== activeIndex) activate(closestIndex);
    };
    const scheduleStoryProgress = () => {
      if (storyFrame) return;
      const schedule = window.requestAnimationFrame || ((callback) => window.setTimeout(callback, 0));
      storyFrame = schedule(updateStoryProgress);
    };

    window.addEventListener("scroll", scheduleStoryProgress, { passive: true });
    window.addEventListener("resize", scheduleStoryProgress, { passive: true });
    scheduleStoryProgress();

    activate(0);
  }

})();
