document.querySelectorAll("[data-v4-guide]").forEach(guide => {
  const root = guide.closest("[data-v4]");
  const summary = guide.querySelector("summary");
  const panel = guide.querySelector(".v4-guide-panel");
  const portrait = guide.querySelector(".v4-guide-portrait");
  const menu = root.querySelector("[data-st-menu]");
  const choices = [...guide.querySelectorAll("[data-guide-choice]")];
  const destinations = [...guide.querySelectorAll("[data-guide-destinations]")];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const moving = () => !reduced.matches && !root.classList.contains("is-paused");
  const moods = {
    suggested: [1.6, -.6, -1, 0, 0],
    skin: [2.6, -1.8, -3, 2, 0],
    care: [3.2, -.3, 2, 0, 2],
    clinics: [3.1, 1.1, 4, 1.8, 1.2],
    visit: [1.8, 2.2, -1.5, 1.7, 2.2],
  };
  let selected = "suggested";
  let animation;
  let closing = false;
  let face;
  let blink;

  function pose(key) {
    if (!portrait) return;
    const [x, y, lean, left, right] = moods[key];
    portrait.dataset.guidePose = key;
    portrait.style.setProperty("--guide-x", x + "px");
    portrait.style.setProperty("--guide-y", y + "px");
    portrait.style.setProperty("--guide-lean", lean + "deg");
    if (!face) return;
    face.querySelector("[data-brow-left]").setAttribute("d", `M34 50 Q40 ${46-left} ${46} ${49-left}`);
    face.querySelector("[data-brow-right]").setAttribute("d", `M54 ${49-right} Q60 ${46-right} 66 50`);
    face.querySelector("[data-mouth]").setAttribute("d", key === "visit"
      ? "M43 67 Q50 70 57 67 Q50 75 43 67Z"
      : "M43 68 Q50 69.5 57 68 Q50 70.8 43 68Z");
  }

  function activateFace() {
    if (!portrait || face) return;
    face = guide.querySelector("[data-guide-rig]").content.firstElementChild.cloneNode(true);
    face.querySelector("image").addEventListener("load", () => { portrait.dataset.rigReady = ""; }, { once: true });
    portrait.append(face);
    pose(selected);
  }

  function settle() {
    animation?.cancel();
    animation = undefined;
    if (closing) guide.open = false;
    closing = false;
    panel.inert = false;
  }

  function show() {
    const wasClosing = closing;
    closing = false;
    settle();
    guide.open = true;
    if (menu) menu.open = false;
    activateFace();
    if (!moving() || !panel.animate) return;
    animation = panel.animate(
      [{ clipPath: "inset(0 0 16% 0)", opacity: wasClosing ? .55 : .18, transform: "translateY(-6px)" },
       { clipPath: "inset(0)", opacity: 1, transform: "translateY(0)" }],
      { duration: 280, easing: "cubic-bezier(.2,.75,.2,1)" },
    );
    portrait?.animate([{ transform: "translateY(8px) rotate(-5deg)" }, { transform: "none" }],
      { duration: 350, easing: "cubic-bezier(.2,.75,.2,1)" });
  }

  function hide() {
    if (!guide.open) return;
    if (panel.contains(document.activeElement)) summary.focus();
    settle();
    if (!moving() || !panel.animate) {
      guide.open = false;
      return;
    }
    closing = true;
    panel.inert = true;
    animation = panel.animate(
      [{ clipPath: "inset(0)", opacity: 1 }, { clipPath: "inset(0 0 22% 0)", opacity: 0 }],
      { duration: 165, easing: "ease-in", fill: "forwards" },
    );
    animation.onfinish = settle;
  }

  choices.forEach(button => {
    button.addEventListener("click", () => {
      selected = button.dataset.guideChoice;
      choices.forEach(item => item.setAttribute("aria-pressed", String(item === button)));
      destinations.forEach(group => { group.hidden = group.dataset.guideDestinations !== selected; });
      pose(selected);
      clearTimeout(blink);
      if (portrait && moving()) {
        portrait.classList.add("is-blinking");
        blink = setTimeout(() => portrait.classList.remove("is-blinking"), 115);
      }
    });
  });
  guide.querySelector(".v4-guide-choices").hidden = false;
  const reactToTarget = event => {
    const target = event.target.closest("[data-guide-choice], [data-guide-looks]");
    if (target) pose(target.dataset.guideChoice || target.dataset.guideLooks);
  };
  panel.addEventListener("focusin", reactToTarget);
  panel.addEventListener("pointerover", event => { if (event.pointerType === "mouse") reactToTarget(event); });
  panel.addEventListener("pointerleave", () => pose(selected));
  panel.addEventListener("focusout", event => { if (!panel.contains(event.relatedTarget)) pose(selected); });
  summary.addEventListener("click", event => {
    event.preventDefault();
    if (guide.open && !closing) hide();
    else show();
  });
  guide.addEventListener("keydown", event => {
    if (event.key !== "Escape" || !guide.open) return;
    event.preventDefault();
    summary.focus();
    hide();
  });
  guide.addEventListener("toggle", () => {
    if (guide.open) {
      activateFace();
      if (menu) menu.open = false;
    }
  });
  menu?.addEventListener("toggle", () => {
    if (menu.open) {
      if (panel.contains(document.activeElement)) menu.querySelector("summary").focus();
      settle();
      guide.open = false;
    }
  });
  const resetMotion = () => {
    if (moving()) return;
    settle();
    portrait?.getAnimations().forEach(effect => effect.cancel());
    portrait?.classList.remove("is-blinking");
  };
  reduced.addEventListener("change", resetMotion);
  root.addEventListener("studio:motion", resetMotion);
  root.querySelector("[data-v4-guide-jump]")?.addEventListener("click", () => {
    if (!guide.open || closing) show();
    summary.focus({ preventScroll: true });
  });
});
