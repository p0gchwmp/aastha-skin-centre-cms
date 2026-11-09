const poses = {
  IDLE: { open:[1,1], brow:[0,0], mouth:[1.5,2.8], turn:0, caption:"Here when you need me." },
  FIELD_FOCUS: { open:[1.04,.96], brow:[1.8,.7], mouth:[1.5,2.8], turn:-4, look:true, caption:"Take it one field at a time." },
  TYPING: { open:[.83,.91], brow:[.4,1.9], mouth:[0,2.2], turn:-2, lift:-2, look:true, caption:"Take your time." },
  INVALID_FIELD: { open:[.91,.84], brow:[2.4,2.4], mouth:[-3,-1.1], turn:3, caption:"A field needs a quick check." },
  CORRECTED_FIELD: { open:[.79,.95], brow:[1.2,2], mouth:[4,6], turn:-3, lift:-2, caption:"That’s sorted." },
  BRANCH_SELECTED: { open:[.78,.92], brow:[2.1,1.1], mouth:[4,6.5], turn:4, gesture:.85, caption:"Clinic preference selected." },
  FORM_READY: { open:[.72,.78], brow:[1.8,1.8], mouth:[5,8], turn:-2, lift:-2, gesture:.8, caption:"Ready to prepare your request." },
  WHATSAPP_PREPARED: { open:[.88,.96], brow:[1.2,2.5], mouth:[4,7], turn:-5, look:true, gesture:1, caption:"Request prepared for WhatsApp." },
  HELP: { open:[1.01,.84], brow:[2.5,.6], mouth:[0,3], turn:5, caption:"Booking information is open." },
};

const reduce = matchMedia("(prefers-reduced-motion: reduce)");
const mobile = matchMedia("(max-width:950px)");
const stageVisible = rig => rig.classList.contains("v4-avatar--mobile") === mobile.matches;
const motionAllowed = () => !reduce.matches && !document.querySelector(".st.is-paused");
const roots = [...document.querySelectorAll("[data-booking-avatar]")];
const positions = new WeakMap();

function drawFace(rig, values) {
  const [left,right,top,bottom] = values;
  rig.querySelector("[data-brow-left]").setAttribute("d", "M34 50 Q40 " + (46-left) + " 46 " + (49-left));
  rig.querySelector("[data-brow-right]").setAttribute("d", "M54 " + (49-right) + " Q60 " + (46-right) + " 66 50");
  rig.querySelector("[data-mouth]").setAttribute("d", "M43 68 Q50 " + (68+top) + " 57 68 Q50 " + (68+bottom) + " 43 68Z");
}

function express(rig, state, gaze = 0, instant = false) {
  const pose = poses[state];
  if (rig.dataset.state === state && rig.dataset.gaze === String(gaze)) return;
  rig.dataset.state = state;
  rig.dataset.gaze = String(gaze);
  const hero = rig.classList.contains("v4-avatar--hero");
  const compact = rig.classList.contains("v4-avatar--mobile");
  rig.style.setProperty("--blush", state === "FORM_READY" || state === "CORRECTED_FIELD" ? .58 : .31);
  rig.style.setProperty("--turn", ((compact || hero) && pose.look ? pose.turn * -.7 : pose.turn) + "deg");
  rig.style.setProperty("--lift", (pose.lift || 0) + "px");
  rig.style.setProperty("--look-x", (pose.look ? (compact || hero ? 1 : -3) : 0) + "px");
  rig.style.setProperty("--look-y", (pose.look ? (compact || hero ? 2.7 : gaze) : 0) + "px");
  rig.style.setProperty("--gesture", pose.gesture || 0);
  rig.style.setProperty("--gesture-turn", state === "WHATSAPP_PREPARED" ? "8deg" : "-14deg");
  rig.querySelectorAll(".guide-eye").forEach((eye,i) => eye.style.setProperty("--eye-open", pose.open[i]));
  const caption = rig.querySelector("[data-guide-caption]");
  if (caption) caption.textContent = pose.caption;

  const target = [...pose.brow, ...pose.mouth];
  const previous = positions.get(rig) || { values:[0,0,1.5,2.8], frame:0 };
  cancelAnimationFrame(previous.frame);
  if (instant || !motionAllowed() || !stageVisible(rig)) {
    drawFace(rig,target);
    positions.set(rig,{values:target,frame:0});
    return;
  }
  const start = performance.now();
  const update = now => {
    const t = Math.min(1,(now-start)/225);
    const eased = 1-(1-t)**3;
    const values = target.map((value,i) => previous.values[i] + (value-previous.values[i])*eased);
    drawFace(rig,values);
    positions.set(rig,{values,frame:t<1?requestAnimationFrame(update):0});
  };
  positions.set(rig,{values:previous.values,frame:requestAnimationFrame(update)});
}

const rigs = roots;
const form = document.querySelector("[data-appointment-form]");
if (form && rigs.length) {
  // Poses use field identity and native validity flags only.
  const controls = [...form.elements].filter(field=>field.willValidate);
  const help = document.querySelector('[data-v4-scene="B03"] details');
  const checked = new Set();
  const blurErrors = new Map();
  let active = null;
  let transient = null;
  let timer = 0;
  let typingTimer = 0;
  let prepared = false;

  const allValid = () => controls.every(field=>field.validity.valid);
  const invalid = () => [...checked].some(field=>!field.validity.valid);
  const gaze = () => active ? Math.max(-2.2,Math.min(2.2,(controls.indexOf(active)-2)*.55)) : 0;
  function render() {
    const state = prepared ? "WHATSAPP_PREPARED"
      : invalid() ? "INVALID_FIELD"
      : transient ? transient.state
      : allValid() ? "FORM_READY"
      : help?.open ? "HELP"
      : active ? "FIELD_FOCUS" : "IDLE";
    rigs.forEach(rig=>express(rig,state,gaze()));
  }
  function clearPulse() {
    clearTimeout(timer);
    clearTimeout(typingTimer);
    transient = null;
  }
  function pulse(state, duration, priority) {
    if (transient?.priority > priority || transient?.state === state) return;
    clearTimeout(timer);
    transient = {state,priority};
    timer = setTimeout(()=>{transient=null;render();},duration);
    render();
  }
  function showBlurError(field) {
    if (field.closest("label")?.querySelector(".st-form-field-note")) return;
    let note = blurErrors.get(field);
    if (!note) {
      note = document.createElement("span");
      note.className = "guide-blur-error";
      note.id = "guide-blur-" + controls.indexOf(field);
      note.setAttribute("role","status");
      field.closest("label")?.append(note);
      blurErrors.set(field,note);
    }
    const description = new Set((field.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean));
    description.add(note.id);
    field.setAttribute("aria-describedby",[...description].join(" "));
    if (!field.hasAttribute("aria-invalid")) {
      field.setAttribute("aria-invalid","true");
      note.dataset.ownsInvalid = "true";
    }
    note.hidden = false;
    note.textContent = field.validity.valueMissing ? "Please complete this field." : "Please check the format for this field.";
  }
  function clearBlurError(field) {
    const note = blurErrors.get(field);
    if (!note) return;
    note.hidden = true;
    const remaining = (field.getAttribute("aria-describedby") || "").split(/\s+/).filter(id=>id && id!==note.id);
    if (remaining.length) field.setAttribute("aria-describedby",remaining.join(" "));
    else field.removeAttribute("aria-describedby");
    if (note.dataset.ownsInvalid === "true" && !field.closest("label")?.querySelector(".st-form-field-note")) {
      field.removeAttribute("aria-invalid");
    }
    delete note.dataset.ownsInvalid;
  }

  form.addEventListener("focusin",event=>{
    if (!controls.includes(event.target)) return;
    active = event.target;
    if (transient?.state === "TYPING") clearPulse();
    render();
  });
  form.addEventListener("focusout",event=>{
    const field = event.target;
    if (!controls.includes(field)) return;
    active = controls.includes(event.relatedTarget) ? event.relatedTarget : null;
    clearTimeout(typingTimer);
    if (!field.validity.valid && (field.required || !field.validity.valueMissing)) {
      checked.add(field);
      showBlurError(field);
      clearPulse();
    }
    render();
  });
  form.addEventListener("invalid",event=>{
    const field = event.target;
    if (!controls.includes(field)) return;
    checked.add(field);
    clearPulse();
    render();
  },true);
  form.addEventListener("input",event=>{
    const field = event.target;
    if (!controls.includes(field)) return;
    prepared = false;
    if (checked.has(field) && field.validity.valid) {
      checked.delete(field);
      clearBlurError(field);
      pulse("CORRECTED_FIELD",850,3);
    } else if (field.matches('textarea,input[type="text"],input[type="tel"],input[type="number"]') && !invalid() && !allValid()) {
      clearTimeout(typingTimer);
      typingTimer = setTimeout(()=>pulse("TYPING",480,1),115);
    }
    render();
  });
  form.addEventListener("change",event=>{
    if (event.target.name === "clinic" && event.target.validity.valid) pulse("BRANCH_SELECTED",880,4);
    render();
  });
  help?.addEventListener("toggle",()=>{
    if (help.open) {
      clearPulse();
      pulse("HELP",1200,1);
    } else if (transient?.state === "HELP") {
      clearPulse();
    }
    render();
  });
  document.addEventListener("aastha:appointment-request-opened",()=>{
    prepared = true;
    clearPulse();
    render();
  });
  mobile.addEventListener("change",()=>{
    rigs.forEach(rig=>delete rig.dataset.state);
    render();
  });
  const startBreathing = () => rigs.forEach(rig => rig.classList.add("guide-motion"));
  form.addEventListener("focusin", startBreathing, { once: true });
  const blink = setInterval(()=>{
    if (!motionAllowed() || document.hidden) return;
    for (const rig of rigs) {
      if (!stageVisible(rig) || !["IDLE","FIELD_FOCUS"].includes(rig.dataset.state)) continue;
      const eyes = [...rig.querySelectorAll(".guide-eye")];
      eyes.forEach((eye, index) => {
        eye.style.setProperty("--blink-speed", index === 0 ? "80ms" : "105ms");
        eye.style.setProperty("--eye-open", .13);
      });
      setTimeout(() => eyes.forEach((eye, index) => {
        eye.style.removeProperty("--blink-speed");
        eye.style.setProperty("--eye-open", poses[rig.dataset.state].open[index]);
      }), 120);
    }
  },4900);
  window.addEventListener("pagehide",event=>{if (!event.persisted) clearInterval(blink);},{once:true});
}
