/**
 * Phase 10.4B — Staging-Only Staff Review Feedback Drawer & Outbound Comms Interceptor.
 * Loaded strictly when AASTHA_STAFF_REVIEW_MODE or AASTHA_STAFF_REVIEW_FEEDBACK is enabled.
 */
(() => {
  const body = document.body;
  if (!body) return;

  const PUBLIC_CLINIC_DIGITS = new Set(["9796676541", "7006613362"]);
  const EMAIL_RE = /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/;
  const MOBILE_RE = /(?<!\d)(?:\+?91[\s-]?)?([6-9]\d{9})(?!\d)/g;
  const AADHAAR_RE = /(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)/;
  const PATIENT_RE = /\b(?:patient\s+(?:name|phone|mobile|id|mrn|record)|uhid|opd\s*no\.?|hiv\s*positive)\b/i;

  function detectClientPii(text) {
    if (!text) return "";
    if (EMAIL_RE.test(text)) return "Please remove email addresses before submitting feedback.";
    for (const m of text.matchAll(MOBILE_RE)) {
      if (!PUBLIC_CLINIC_DIGITS.has(m[1])) {
        return "Please remove personal phone numbers before submitting feedback.";
      }
    }
    if (AADHAAR_RE.test(text)) return "Please remove 12-digit identification numbers.";
    if (PATIENT_RE.test(text)) return "Do not include patient identifiers or private medical records.";
    return "";
  }

  function describeDevice() {
    const ua = navigator.userAgent || "";
    const touch = navigator.maxTouchPoints > 0 || "ontouchstart" in window;
    let family = "Desktop";
    if (/iPhone/i.test(ua)) family = "iPhone";
    else if (/iPad/i.test(ua)) family = "iPad";
    else if (/Android/i.test(ua) && /Mobile/i.test(ua)) family = "Android Phone";
    else if (/Android/i.test(ua)) family = "Android Tablet";
    else if (window.innerWidth <= 700 && touch) family = "Mobile Touch";
    else if (window.innerWidth <= 1024 && touch) family = "Tablet Touch";
    return `${family} (${window.innerWidth}×${window.innerHeight})`;
  }

  // ---- 1. Outbound communication interception (WhatsApp / tel:) in Staff Review Mode ----
  const interceptComms = body.dataset.staffReviewInterceptComms === "true";
  const commsDialog = document.querySelector("[data-staff-comms-dialog]");
  const commsBackdrop = document.querySelector("[data-staff-comms-backdrop]");
  let commsReturnFocus = null;

  function openCommsPreview({ kind, destination, lines }) {
    if (!commsDialog || !commsBackdrop) return;
    commsReturnFocus = document.activeElement;
    const kindEl = commsDialog.querySelector("[data-sr-comms-kind]");
    const destEl = commsDialog.querySelector("[data-sr-comms-dest]");
    const wrapEl = commsDialog.querySelector("[data-sr-comms-msg-wrap]");
    const msgEl = commsDialog.querySelector("[data-sr-comms-msg]");
    const copyBtn = commsDialog.querySelector("[data-sr-comms-copy]");
    const statusEl = commsDialog.querySelector("[data-sr-comms-status]");

    if (kindEl) kindEl.textContent = kind || "External clinic communication";
    if (destEl) destEl.textContent = destination || "Clinic reception";
    const text = Array.isArray(lines) ? lines.join("\n") : String(lines || "");
    if (wrapEl && msgEl && copyBtn) {
      if (text.trim()) {
        msgEl.value = text;
        wrapEl.hidden = false;
        copyBtn.hidden = false;
      } else {
        msgEl.value = "";
        wrapEl.hidden = true;
        copyBtn.hidden = true;
      }
    }
    if (statusEl) {
      statusEl.hidden = true;
      statusEl.textContent = "";
    }
    commsBackdrop.hidden = false;
    commsDialog.hidden = false;
    const closeBtn = commsDialog.querySelector("[data-staff-comms-close]");
    if (closeBtn) closeBtn.focus();
  }

  function closeCommsPreview() {
    if (!commsDialog || !commsBackdrop) return;
    commsDialog.hidden = true;
    commsBackdrop.hidden = true;
    if (commsReturnFocus && typeof commsReturnFocus.focus === "function") {
      commsReturnFocus.focus();
    }
  }

  if (interceptComms && commsDialog) {
    document.addEventListener("aastha:staff-review-comms-intercepted", (ev) => {
      const detail = ev.detail || {};
      openCommsPreview({
        kind: detail.kind === "whatsapp_appointment" ? "WhatsApp appointment request" : "WhatsApp reception message",
        destination: detail.destination || "WhatsApp reception",
        lines: detail.lines || [],
      });
    });

    document.addEventListener("click", (ev) => {
      const anchor = ev.target?.closest?.("a[href]");
      if (!anchor) return;
      const href = String(anchor.getAttribute("href") || "").trim();
      if (/^tel:/i.test(href)) {
        ev.preventDefault();
        openCommsPreview({
          kind: "Phone call to clinic reception",
          destination: href.replace(/^tel:/i, ""),
          lines: [],
        });
      } else if (/^https?:\/\/(?:wa\.me|(?:api\.)?whatsapp\.com)\//i.test(href)) {
        ev.preventDefault();
        let textPreview = "";
        try {
          const parsed = new URL(href);
          textPreview = parsed.searchParams.get("text") || "";
        } catch (_) {}
        openCommsPreview({
          kind: "WhatsApp link to clinic reception",
          destination: href.split("?")[0],
          lines: textPreview ? [textPreview] : [],
        });
      }
    }, true);

    commsDialog.querySelectorAll("[data-staff-comms-close]").forEach((btn) =>
      btn.addEventListener("click", closeCommsPreview)
    );
    commsBackdrop?.addEventListener("click", closeCommsPreview);
    commsDialog.querySelector("[data-sr-comms-copy]")?.addEventListener("click", async () => {
      const msgEl = commsDialog.querySelector("[data-sr-comms-msg]");
      const statusEl = commsDialog.querySelector("[data-sr-comms-status]");
      if (!msgEl?.value) return;
      try {
        await navigator.clipboard.writeText(msgEl.value);
        if (statusEl) {
          statusEl.textContent = "Preview text copied to clipboard.";
          statusEl.hidden = false;
        }
      } catch (_) {
        msgEl.select();
        document.execCommand("copy");
      }
    });
  }

  // ---- 2. Staff Review "Suggest an improvement" feedback drawer ----
  const dialog = document.querySelector("[data-staff-feedback-dialog]");
  const backdrop = document.querySelector("[data-staff-feedback-backdrop]");
  if (!dialog || !backdrop) return;

  const form = dialog.querySelector("[data-staff-feedback-form]");
  const resultBox = dialog.querySelector("[data-sr-result]");
  const errorBox = dialog.querySelector("[data-sr-error]");
  const categorySelect = dialog.querySelector("[data-sr-category]");
  const trackNote = dialog.querySelector("[data-sr-track-note]");
  const screenshotInput = dialog.querySelector("[data-sr-screenshot]");
  const fileStatus = dialog.querySelector("[data-sr-file-status]");
  const reportTextarea = dialog.querySelector("[data-sr-report-text]");
  const copyStatus = dialog.querySelector("[data-sr-copy-status]");

  let returnFocus = null;
  let lastExportRecord = null;
  let localScreenshotDataName = "";

  function updateTrackNote() {
    if (!categorySelect || !trackNote) return;
    if (categorySelect.value === "medical_correction") {
      trackNote.innerHTML =
        "Routes to: <strong>Medical Content Approval (requires Dr. Cheena Langer's sign-off)</strong>";
      trackNote.classList.add("sr-track-pill--medical");
    } else {
      trackNote.innerHTML = "Routes to: <strong>Design, Content &amp; Technical</strong>";
      trackNote.classList.remove("sr-track-pill--medical");
    }
  }

  function refreshMeta() {
    const urlEl = dialog.querySelector("[data-sr-meta-url]");
    const devEl = dialog.querySelector("[data-sr-meta-device]");
    const relEl = dialog.querySelector("[data-sr-meta-release]");
    if (urlEl) urlEl.textContent = window.location.href;
    if (devEl) devEl.textContent = describeDevice();
    if (relEl) relEl.textContent = body.dataset.releaseId || "local-review";
    updateTrackNote();
  }

  function openFeedback() {
    returnFocus = document.activeElement;
    refreshMeta();
    if (errorBox) {
      errorBox.hidden = true;
      errorBox.textContent = "";
    }
    backdrop.hidden = false;
    dialog.hidden = false;
    categorySelect?.focus();
  }

  function closeFeedback() {
    dialog.hidden = true;
    backdrop.hidden = true;
    if (returnFocus && typeof returnFocus.focus === "function") {
      returnFocus.focus();
    }
  }

  document.querySelectorAll("[data-staff-feedback-open]").forEach((btn) =>
    btn.addEventListener("click", openFeedback)
  );
  dialog.querySelectorAll("[data-staff-feedback-close]").forEach((btn) =>
    btn.addEventListener("click", closeFeedback)
  );
  backdrop.addEventListener("click", closeFeedback);
  categorySelect?.addEventListener("change", updateTrackNote);

  screenshotInput?.addEventListener("change", () => {
    const f = screenshotInput.files && screenshotInput.files[0];
    if (!f) {
      localScreenshotDataName = "";
      if (fileStatus) fileStatus.hidden = true;
      return;
    }
    if (f.size > 5 * 1024 * 1024) {
      screenshotInput.value = "";
      localScreenshotDataName = "";
      if (fileStatus) {
        fileStatus.textContent = "Please choose an image under 5 MB.";
        fileStatus.hidden = false;
      }
      return;
    }
    localScreenshotDataName = `${f.name} (${Math.round(f.size / 1024)} KB)`;
    if (fileStatus) {
      fileStatus.textContent = `Noted locally: ${localScreenshotDataName} — attach this file alongside your copied report when sharing with the clinic coordinator.`;
      fileStatus.hidden = false;
    }
  });

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      if (!dialog.hidden) closeFeedback();
      if (commsDialog && !commsDialog.hidden) closeCommsPreview();
    }
  });

  form?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (!errorBox) return;
    errorBox.hidden = true;
    errorBox.textContent = "";

    const fd = new FormData(form);
    const payload = {
      category: String(fd.get("category") || "content_correction"),
      reviewerName: String(fd.get("reviewerName") || "").trim(),
      summary: String(fd.get("summary") || "").trim(),
      details: String(fd.get("details") || "").trim(),
      pageUrl: window.location.href,
      pageTitle: document.title || "",
      releaseId: body.dataset.releaseId || "local-review",
      deviceSummary: describeDevice(),
      viewportWidth: window.innerWidth,
      viewportHeight: window.innerHeight,
      hasScreenshotAttached: Boolean(localScreenshotDataName),
    };

    if (payload.summary.length < 4) {
      errorBox.textContent = "Please enter a brief summary (at least 4 characters).";
      errorBox.hidden = false;
      return;
    }
    if (payload.details.length < 6) {
      errorBox.textContent = "Please describe the suggested correction or issue.";
      errorBox.hidden = false;
      return;
    }

    const piiErr = detectClientPii(`${payload.summary}\n${payload.details}\n${payload.reviewerName}`);
    if (piiErr) {
      errorBox.textContent = piiErr;
      errorBox.hidden = false;
      return;
    }

    const submitBtn = dialog.querySelector("[data-sr-submit]");
    if (submitBtn) submitBtn.disabled = true;

    try {
      const resp = await fetch("/__staff-review/feedback/", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const json = await resp.json().catch(() => ({}));
      if (!resp.ok || !json.ok) {
        errorBox.textContent = json.message || "Could not prepare feedback report. Please check your entries.";
        errorBox.hidden = false;
        return;
      }

      lastExportRecord = json.exportRecord || payload;
      if (localScreenshotDataName) {
        lastExportRecord.localScreenshotFileName = localScreenshotDataName;
      }

      const refEl = dialog.querySelector("[data-sr-result-ref]");
      const trEl = dialog.querySelector("[data-sr-result-track]");
      const noteEl = dialog.querySelector("[data-sr-result-note]");
      if (refEl) refEl.textContent = json.referenceCode || "FB-PREPARED";
      if (trEl) {
        trEl.textContent =
          json.reviewTrack === "medical_approval"
            ? "Medical Content Approval"
            : "Design, Content & Technical";
      }
      if (noteEl) {
        noteEl.textContent =
          json.ephemeralStorageNotice ||
          "Copy or download this feedback report and share it with the clinic coordinator.";
      }
      if (reportTextarea) {
        reportTextarea.value = json.copyableMarkdown || JSON.stringify(lastExportRecord, null, 2);
      }
      if (copyStatus) {
        copyStatus.hidden = true;
        copyStatus.textContent = "";
      }
      form.hidden = true;
      if (resultBox) resultBox.hidden = false;
    } catch (_) {
      errorBox.textContent = "Network error while preparing feedback. Please retry.";
      errorBox.hidden = false;
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });

  dialog.querySelector("[data-sr-copy-report]")?.addEventListener("click", async () => {
    if (!reportTextarea?.value) return;
    try {
      await navigator.clipboard.writeText(reportTextarea.value);
      if (copyStatus) {
        copyStatus.textContent = "Feedback report copied — paste it in your clinic review channel.";
        copyStatus.hidden = false;
      }
    } catch (_) {
      reportTextarea.select();
      document.execCommand("copy");
      if (copyStatus) {
        copyStatus.textContent = "Feedback report selected and copied.";
        copyStatus.hidden = false;
      }
    }
  });

  dialog.querySelector("[data-sr-download-json]")?.addEventListener("click", () => {
    if (!lastExportRecord) return;
    const blob = new Blob([JSON.stringify(lastExportRecord, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${lastExportRecord.referenceCode || "aastha-staff-feedback"}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    if (copyStatus) {
      copyStatus.textContent = "Downloaded portable JSON report (importable into the Wagtail Feedback Register).";
      copyStatus.hidden = false;
    }
  });

  dialog.querySelector("[data-sr-new-entry]")?.addEventListener("click", () => {
    form?.reset();
    localScreenshotDataName = "";
    if (fileStatus) fileStatus.hidden = true;
    if (resultBox) resultBox.hidden = true;
    if (form) form.hidden = false;
    refreshMeta();
  });
})();
