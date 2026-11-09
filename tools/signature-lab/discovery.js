const atlas = document.querySelector("[data-atlas]");
const index = atlas.querySelector(".atlas-index");
const choices = [...index.querySelectorAll("[data-index]")];
const plates = [...atlas.querySelectorAll("[data-plate]")];
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const bound = (i, total) => (i + total) % total;
let current = -1;
let effects = [];

function clearEffects() {
  effects.forEach(effect => effect.cancel());
  effects = [];
}

function select(next, animate) {
  if (current === next) return;
  const direction = next > current ? 1 : -1;
  clearEffects();
  current = next;
  choices.forEach((choice, i) => {
    choice.setAttribute("aria-selected", String(i === next));
    choice.tabIndex = i === next ? 0 : -1;
    plates[i].hidden = i !== next;
  });
  const plate = plates[next];
  atlas.dataset.specialty = plate.id.replace("plate-", "");
  const media = plate.querySelector("template[data-plate-image]");
  if (media) media.replaceWith(media.content.cloneNode(true));
  if (!animate || reduced.matches || !plate.animate) return;
  const window = plate.querySelector(".plate-window");
  const image = window.firstElementChild;
  const timing = { duration: 465, easing: "cubic-bezier(.2,.75,.25,1)" };
  effects = [
    image.animate([{ transform: `translateX(${direction * 10}%) scale(1.2)`, opacity: .28 },
                   { transform: "none", opacity: 1 }], timing),
    plate.querySelector(".plate-number").animate([{ transform: `translateX(${direction * 21}px)`, opacity: .5 },
                                                   { transform: "none", opacity: 1 }], timing),
    plate.querySelector(".plate-reading").animate([{ transform: "translateY(12px)", opacity: .6 },
                                                    { transform: "none", opacity: 1 }],
      { duration: 350, delay: 75, easing: timing.easing, fill: "backwards" }),
  ];
}

function activate(i, focus = false) {
  select(i, true);
  history.replaceState(null, "", choices[i].hash);
  if (focus) choices[i].focus();
}

index.setAttribute("role", "tablist");
choices.forEach((choice, i) => {
  const plate = plates[i];
  choice.setAttribute("role", "tab");
  choice.setAttribute("aria-controls", plate.id);
  plate.setAttribute("role", "tabpanel");
  plate.setAttribute("aria-labelledby", choice.id);
  choice.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    activate(i);
  });
  choice.addEventListener("keydown", event => {
    if (event.key === " ") {
      event.preventDefault();
      activate(i);
      return;
    }
    const moves = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: choices.length - 1 };
    if (!(event.key in moves)) return;
    event.preventDefault();
    activate(bound(moves[event.key], choices.length), true);
  });
});
const hashIndex = () => Math.max(0, choices.findIndex(choice => choice.hash === location.hash));
select(hashIndex(), false);
atlas.dataset.plateReady = "";
window.addEventListener("hashchange", () => select(hashIndex(), false));
reduced.addEventListener("change", clearEffects);
window.addEventListener("pagehide", clearEffects);
