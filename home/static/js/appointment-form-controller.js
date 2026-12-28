(() => {
  const FORM_SELECTOR = "[data-appointment-form]";

  const digits = value => String(value || "").replace(/\D/g, "");
  const valueFor = (data, ...names) => {
    for (const name of names) {
      const value = String(data.get(name) || "").trim();
      if (value) return value;
    }
    return "";
  };

  /**
   * Canonical shared appointment utilities exposed on window.AasthaAppointmentCore
   * so /book-appointment/ and Derma Dew share one exact validation & WhatsApp format.
   */
  function getTodayIST() {
    try {
      const parts = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Kolkata",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
      }).formatToParts(new Date());
      const map = Object.fromEntries(parts.map(p => [p.type, p.value]));
      if (map.year && map.month && map.day) return `${map.year}-${map.month}-${map.day}`;
    } catch (_) {}
    const now = new Date();
    return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  }

  function validateDraft(draft = {}) {
    const errors = {};
    const name = String(draft.name || "").trim();
    const mobile = digits(draft.mobile).slice(0, 10);
    const clinic = String(draft.clinic || "").trim();
    const concern = String(draft.concern || "").trim();
    const date = String(draft.date || "").trim();
    const today = getTodayIST();

    if (!name || name.length < 2) errors.name = "Please enter your full name.";
    if (!/^\d{10}$/.test(mobile)) errors.mobile = "Enter a valid 10-digit mobile number.";
    if (!clinic) errors.clinic = "Please select a preferred clinic branch.";
    if (date && /^\d{4}-\d{2}-\d{2}$/.test(date) && date < today) {
      errors.date = "Please choose today or a future date.";
    }
    if (draft.requireConsent && !draft.consent) {
      errors.consent = "Please confirm that reception may contact you about this request.";
    }
    return {
      valid: Object.keys(errors).length === 0,
      errors,
      normalised: {
        name,
        mobile,
        age: String(draft.age || "").trim(),
        gender: String(draft.gender || "").trim(),
        clinic: clinic || "No preference",
        concern: concern || "Not sure — need a dermatologist assessment",
        date,
        time: String(draft.time || "").trim() || "Any available time",
        message: String(draft.message || "").trim(),
        consent: Boolean(draft.consent)
      }
    };
  }

  function buildMessageLines(draft = {}) {
    const d = validateDraft(draft).normalised;
    return [
      "Appointment request — Aastha Skin Centre",
      `Name: ${d.name}`,
      `Mobile: ${d.mobile}`,
      d.age ? `Age: ${d.age}` : "",
      d.gender ? `Gender: ${d.gender}` : "",
      `Clinic: ${d.clinic}`,
      d.concern ? `Concern: ${d.concern}` : "",
      d.date ? `Preferred date: ${d.date}` : "",
      `Preferred time: ${d.time || "Any available time"}`,
      d.message ? `Message: ${d.message}` : "",
      "",
      document.body?.dataset.appointmentConfirmationText ||
        "Submitting this form requests an appointment. It is confirmed only after the clinic contacts you."
    ].filter(line => line !== "");
  }

  function getOfficialWhatsAppBase() {
    const configuredUrl = document.body?.dataset.whatsappUrl || "";
    if (configuredUrl && /^https:\/\/(?:wa\.me|(?:api\.)?whatsapp\.com)\//i.test(configuredUrl)) {
      return configuredUrl;
    }
    const whatsappNumber = digits(
      document.body?.dataset.whatsappMobile || "7006613362"
    ).slice(-10);
    return `https://wa.me/91${whatsappNumber || "7006613362"}`;
  }

  function buildWhatsAppUrl(draft = {}) {
    const lines = buildMessageLines(draft);
    const base = getOfficialWhatsAppBase();
    const sep = base.includes("?") ? "&" : "?";
    return `${base}${sep}text=${encodeURIComponent(lines.join("\n"))}`;
  }

  let _lastSubmitSignature = "";
  let _lastSubmitTime = 0;

  function openWhatsAppRequest(draft = {}, source = "appointment_form") {
    const check = validateDraft(draft);
    if (!check.valid) return { opened: false, errors: check.errors, url: "" };
    const d = check.normalised;
    const url = buildWhatsAppUrl(d);

    // Protect against rapid double-clicks opening duplicate WhatsApp tabs / duplicate submits
    const sig = `${d.clinic}|${d.mobile}|${d.date}|${d.time}`;
    const nowMs = Date.now();
    if (sig === _lastSubmitSignature && nowMs - _lastSubmitTime < 2000) {
      return { opened: false, debounced: true, url, lines: buildMessageLines(d) };
    }
    _lastSubmitSignature = sig;
    _lastSubmitTime = nowMs;

    // Deliberately expose only non-sensitive conversion dimensions. Patient
    // names, mobile numbers, concerns and notes are never sent to analytics.
    document.dispatchEvent(
        new CustomEvent("aastha:appointment-request-opened", {
          detail: {
            source,
            clinic: d.clinic,
            hasPreferredDate: Boolean(d.date),
            hasPreferredTime: Boolean(d.time && d.time !== "Any available time"),
            handoffStatus: "prepared_not_confirmed"
          }
        })
      );

    // Deterministic client idempotency token (survives page refresh & repeated voice commands)
    function _fnv1a(str) {
      let h = 2166136261;
      for (let i = 0; i < str.length; i++) {
        h ^= str.charCodeAt(i);
        h = Math.imul(h, 16777619);
      }
      return (h >>> 0).toString(36);
    }
    const idempotencyKey = `ast-${getTodayIST().replace(/-/g, "")}-${_fnv1a(`${d.clinic}|${d.mobile}|${d.date}|${d.time}`)}`;

    // Optional gated reception intake (STRICTLY OFF by default unless server flag enabled!)
    let receptionPromise = null;
    if (document.body?.dataset.receptionCaptureEnabled === "true") {
      receptionPromise = fetch("/__appointment-request/submit/", {
        method: "POST",
        credentials: "same-origin",
        keepalive: true,
        headers: {
          "Content-Type": "application/json",
          "Idempotency-Key": idempotencyKey
        },
        body: JSON.stringify({
          name: d.name,
          mobile: d.mobile,
          clinic: d.clinic,
          date: d.date,
          time: d.time,
          concern: d.concern,
          source: source === "derma_dew_concierge" ? "derma_dew" : "website_form",
          whatsappPrepared: true,
          consent: true,
          idempotencyKey
        })
      })
        .then(r => (r.ok ? r.json() : null))
        .catch(() => null);
    }

    const win = window.open(url, "_blank", "noopener,noreferrer");
    return {
      opened: Boolean(win),
      blockedByPopup: !win,
      url,
      lines: buildMessageLines(d),
      receptionPromise
    };
  }

  window.AasthaAppointmentCore = {
    getTodayIST,
    validateDraft,
    buildMessageLines,
    buildWhatsAppUrl,
    getOfficialWhatsAppBase,
    openWhatsAppRequest
  };

  function prefillNonSensitiveFromQuery(form) {
    try {
      const params = new URLSearchParams(window.location.search);
      // STRICT PRIVACY: URL query params ONLY carry non-sensitive logistics (clinic, date, time).
      // Medical concerns, names, phones, and notes are NEVER accepted or placed in URLs!
      const clinicParam = (params.get("clinic") || "").trim();
      const dateParam = (params.get("date") || "").trim();
      const timeParam = (params.get("time") || "").trim();

      if (clinicParam) {
        const sel = form.querySelector('[name="clinic"], [name="branch"]');
        if (sel) {
          const match = [...sel.options].find(
            o => o.value.toLowerCase() === clinicParam.toLowerCase() || o.textContent.trim().toLowerCase() === clinicParam.toLowerCase()
          );
          if (match) sel.value = match.value;
        }
      }
      if (dateParam && /^\d{4}-\d{2}-\d{2}$/.test(dateParam)) {
        const dateEl = form.querySelector('[name="date"], [name="preferred_date"], [data-appointment-date]');
        if (dateEl && (!dateEl.min || dateParam >= dateEl.min)) dateEl.value = dateParam;
      }
      if (timeParam) {
        const timeEl = form.querySelector('[name="time"], [name="preferred_time"]');
        if (timeEl && timeEl.tagName === "SELECT") {
          const match = [...timeEl.options].find(
            o => o.value.toLowerCase() === timeParam.toLowerCase() || o.textContent.trim().toLowerCase() === timeParam.toLowerCase()
          );
          if (match) timeEl.value = match.value;
        }
      }
    } catch (_) {}
  }

  const initialiseForm = form => {
    if (form.dataset.appointmentController === "v2") return;
    form.dataset.appointmentController = "v2";

    const mobile = form.querySelector('[name="mobile"]');
    mobile?.addEventListener("input", () => {
      mobile.value = digits(mobile.value).slice(0, 10);
      mobile.setCustomValidity("");
    });

    const date = form.querySelector(
      '[name="date"], [name="preferred_date"], [data-appointment-date]'
    );
    if (date && !date.min) {
      date.min = getTodayIST();
    }

    prefillNonSensitiveFromQuery(form);
  };

  document.querySelectorAll(FORM_SELECTOR).forEach(initialiseForm);

  // This capture-phase listener is the single owner of appointment submission.
  // Older page bundles contain two bubble-phase handlers; stopping propagation
  // here prevents duplicate WhatsApp tabs and inconsistent field mappings.
  document.addEventListener(
    "submit",
    event => {
      const form = event.target.closest?.(FORM_SELECTOR);
      if (!form) return;

      event.preventDefault();
      event.stopImmediatePropagation();
      initialiseForm(form);

      if (!form.reportValidity()) return;

      const data = new FormData(form);
      const mobileInput = form.querySelector('[name="mobile"]');
      const mobile = digits(valueFor(data, "mobile")).slice(0, 10);
      if (!/^\d{10}$/.test(mobile)) {
        mobileInput?.setCustomValidity("Enter a valid 10-digit mobile number.");
        mobileInput?.reportValidity();
        mobileInput?.focus();
        return;
      }

      const draft = {
        name: valueFor(data, "name"),
        mobile,
        age: valueFor(data, "age"),
        gender: valueFor(data, "gender"),
        clinic: valueFor(data, "clinic", "branch") || "No preference",
        concern: valueFor(data, "concern"),
        date: valueFor(data, "date", "preferred_date"),
        time: valueFor(data, "time", "preferred_time"),
        message: valueFor(data, "message", "notes"),
        consent: true
      };

      openWhatsAppRequest(draft, "appointment_form");

      const status = form.querySelector("[data-form-status]");
      if (status) {
        status.hidden = false;
        status.textContent =
          "WhatsApp has opened with your appointment request. Send the message to complete your request; the clinic will confirm availability.";
      }
    },
    true
  );
})();
