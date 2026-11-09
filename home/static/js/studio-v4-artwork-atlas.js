const atlas = document.querySelector("[data-artwork-atlas]");
if (atlas) {
  const revealPhoto = () => {
    if (!atlas.dataset.selected) return;
    const image = atlas.querySelector("[data-atlas-panel]:not([hidden]) template[data-review-photo]");
    if (image) image.replaceWith(image.content.cloneNode(true));
  };
  const observer = new MutationObserver(revealPhoto);
  observer.observe(atlas, { attributes: true, attributeFilter: ["data-selected"] });
  revealPhoto();
  window.addEventListener("pagehide", event => {
    if (!event.persisted) observer.disconnect();
  });
}
