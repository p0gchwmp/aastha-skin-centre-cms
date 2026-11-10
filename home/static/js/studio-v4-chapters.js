document.querySelectorAll("[data-v4-chapter]").forEach(chapter => {
  const navigation = chapter.closest(".st-reading-contents").querySelector("nav");
  const links = [...navigation.querySelectorAll("a[href^='#']")];
  const label = chapter.querySelector("span");
  const meter = chapter.querySelector("progress");
  if (!links.length) return;
  meter.max = links.length;
  let previous = -1;

  const update = () => {
    const active = links.findIndex(link => link.getAttribute("aria-current") === "location");
    if (active < 0 || active === previous) return;
    previous = active;
    const index = active + 1;
    label.textContent = `Chapter ${index} of ${links.length}`;
    meter.value = index;
    chapter.hidden = false;
  };
  const observer = new MutationObserver(update);
  observer.observe(navigation, { subtree: true, attributes: true, attributeFilter: ["aria-current"] });
  window.addEventListener("pagehide", event => {
    if (!event.persisted) observer.disconnect();
  });
  update();
});
