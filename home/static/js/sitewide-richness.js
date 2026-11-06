const root = document.querySelector("[data-richness].ce-inner");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const motionPreference = "aastha-motion-paused";
const ease = "cubic-bezier(.16, 1, .3, 1)";

function readPausePreference() {
  try { return sessionStorage.getItem(motionPreference) === "true"; }
  catch { return false; }
}

function canAnimate() {
  return !reducedMotion.matches && !root.hasAttribute("data-motion-paused");
}

function setUpMotionPreference() {
  const bar = root.querySelector("[data-motion-preference]");
  const button = bar.querySelector("button");
  const refresh = () => {
    const paused = readPausePreference();
    root.toggleAttribute("data-motion-paused", paused);
    button.setAttribute("aria-pressed", String(paused));
    button.textContent = paused ? "Resume motion" : "Pause motion";
    button.hidden = reducedMotion.matches;
    if (!canAnimate()) {
      for (const animation of root.getAnimations({ subtree: true })) animation.cancel();
    }
  };
  button.addEventListener("click", () => {
    const paused = !root.hasAttribute("data-motion-paused");
    try { sessionStorage.setItem(motionPreference, String(paused)); }
    catch {
      root.toggleAttribute("data-motion-paused", paused);
      button.setAttribute("aria-pressed", String(paused));
      button.textContent = paused ? "Resume motion" : "Pause motion";
      if (paused) root.getAnimations({ subtree: true }).forEach(animation => animation.cancel());
      return;
    }
    refresh();
  });
  window.addEventListener("pageshow", refresh);
  reducedMotion.addEventListener("change", refresh);
  refresh();
}

function setUpDisclosureMotion() {
  const menu = root.querySelector(".ce-navigation");
  let fromPointer = false;
  let animation;
  menu.querySelector("summary").addEventListener("click", event => {
    fromPointer = event.detail > 0;
  });
  menu.addEventListener("toggle", () => {
    animation?.cancel();
    if (menu.open && fromPointer && canAnimate()) {
      animation = menu.querySelector(".ce-navigation-panel").animate(
        [{ transform: "translateY(-6px)", opacity: 0.85 }, { transform: "translateY(0)", opacity: 1 }],
        { duration: 170, easing: ease }
      );
    }
    fromPointer = false;
  });
}

function trackChapters(container, index, progress) {
  const chapters = [...index.querySelectorAll('a[href^="#"]')].flatMap(link => {
    const target = document.getElementById(link.hash.slice(1));
    return target ? [{ link, target }] : [];
  });
  if (!chapters.length) return;

  let positions = [];
  let bounds;
  let active;
  let frame = 0;
  let needsMeasure = true;
  const fill = progress?.firstElementChild;

  function update() {
    frame = 0;
    const y = window.scrollY;
    if (needsMeasure) {
      const { top, bottom } = container.getBoundingClientRect();
      bounds = [top + y, bottom + y];
      positions = chapters.flatMap(chapter =>
        chapter.target.getClientRects().length
          ? [{ chapter, top: chapter.target.getBoundingClientRect().top + y }]
          : []
      );
      needsMeasure = false;
    }
    const readingLine = y + Math.min(220, window.innerHeight * 0.28);
    let current = positions[0]?.chapter;
    for (const entry of positions) {
      if (entry.top > readingLine) break;
      current = entry.chapter;
    }
    if (current !== active) {
      active?.link.removeAttribute("aria-current");
      active?.target.removeAttribute("data-current-section");
      current?.link.setAttribute("aria-current", "location");
      current?.target.setAttribute("data-current-section", "");
      active = current;
    }
    if (fill) {
      progress.hidden = readingLine < bounds[0] || y >= bounds[1];
      if (!progress.hidden && canAnimate()) {
        const length = Math.max(1, bounds[1] - bounds[0] - window.innerHeight);
        const fraction = Math.min(1, Math.max(0, (y - bounds[0]) / length));
        fill.style.transform = `scaleX(${fraction})`;
      }
    }
  }

  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }

  function measure() {
    needsMeasure = true;
    schedule();
  }

  const observer = new ResizeObserver(measure);
  observer.observe(container);
  root.addEventListener("click", event => {
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    const chapter = chapters.find(entry => entry.link.hash === link.hash);
    if (!chapter) return;
    let details = chapter.target.closest("details");
    while (details) {
      details.open = true;
      details = details.parentElement.closest("details");
    }
    if (innerWidth <= 767 && index.contains(link)) index.closest("details")?.removeAttribute("open");
    measure();
  });
  root.addEventListener("toggle", measure, true);
  container.addEventListener("input", measure);
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", measure, { passive: true });
  window.addEventListener("pageshow", measure);
  measure();
}

function showFieldErrors(form) {
  const messages = new Map();
  function update(field) {
    if (!field.willValidate || !field.name) return;
    let error = messages.get(field);
    if (!error && !field.validity.valid) {
      error = document.createElement("span");
      error.className = "sr-field-error";
      error.id = `request-error-${field.name}`;
      const label = field.closest("label");
      label.insertAdjacentElement(label.classList.contains("v37-consent") ? "afterend" : "beforeend", error);
      const describedBy = field.getAttribute("aria-describedby");
      field.setAttribute("aria-describedby", [describedBy, error.id].filter(Boolean).join(" "));
      messages.set(field, error);
    }
    if (!error) return;
    error.hidden = field.validity.valid;
    error.textContent = field.validity.valid ? "" : field.validationMessage;
    if (field.validity.valid) field.removeAttribute("aria-invalid");
    else field.setAttribute("aria-invalid", "true");
  }
  form.addEventListener("invalid", event => update(event.target), true);
  for (const type of ["input", "change"]) {
    form.addEventListener(type, event => {
      if (messages.has(event.target)) update(event.target);
    });
  }
}

if (root) {
  setUpMotionPreference();
  setUpDisclosureMotion();
  const editorialEdge = root.querySelector(
    ".ce-doctor-cover figure, .ce-journal-feature figure, .ce-clinic-hours"
  );
  if (editorialEdge) {
    const reveal = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      if (canAnimate()) editorialEdge.setAttribute("data-edge-arrived", "");
      reveal.disconnect();
    }, { threshold: 0.3 });
    reveal.observe(editorialEdge);
  }
  const guide = root.querySelector("[data-reading-guide]");
  const toc = guide?.querySelector(".ce-toc nav");
  if (toc) {
    trackChapters(guide, toc, guide.querySelector("[data-reading-progress]"));
    guide.querySelector(".sr-back-to-contents a")?.addEventListener("click", () => {
      toc.closest("details").open = true;
    });
  }
  const directory = root.querySelector("[data-directory]");
  const index = directory?.querySelector("[data-chapter-index]");
  if (index) trackChapters(directory, index);
  const issue = root.querySelector(".sr-issue-index");
  const stories = root.querySelector(".ce-journal-index");
  if (issue && stories) trackChapters(stories, issue);
  const requestForm = root.querySelector("[data-appointment-form]");
  if (requestForm) showFieldErrors(requestForm);
}
