document.querySelectorAll("[data-v4-guide]").forEach(guide => {
  const summary = guide.querySelector("summary");
  const menu = guide.closest("[data-v4]").querySelector("[data-st-menu]");
  guide.addEventListener("keydown", event => {
    if (event.key !== "Escape" || !guide.open) return;
    event.preventDefault();
    guide.open = false;
    summary.focus();
  });
  guide.addEventListener("toggle", () => {
    if (guide.open && menu) menu.open = false;
  });
  menu?.addEventListener("toggle", () => {
    if (menu.open) guide.open = false;
  });
  guide.closest("[data-v4]").querySelector("[data-v4-guide-jump]")?.addEventListener("click", () => {
    guide.open = true;
  });
});
