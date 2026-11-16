# Artwork inspector — narrow residual review

17 November 2026. Environment: installed desktop Chrome driven through Playwright/CDP, isolated local Wagtail fixture, touch emulation. This is not a physical handset test. Native browser-toolbar zoom remains **UNVERIFIED**; the earlier native-window confidence limitation has not been represented as resolved.

## Confirmed failure

Before the correction, all 12 settled touch cases passed: A/B/C at 320×480 and 390×480, each at ordinary and 200% root text size, with full-image/detail inspection, pan, Close, focus return, Enter and Escape. However, a one-step synthetic horizontal fling followed by only 200ms settling caused the first Close tap to fail in **3/3** trials. The visible Close button passed hit testing. Event tracing recorded touchstart/touchend and pointer events reaching that button, but Chrome suppressed the compatibility click. A later settled tap worked.

Evidence is retained in `audit-artifacts/curated-visual-expansion-2026-11-17/browser-review.json` and `touch-event-trace.json`. This is a reproducible emulated browser defect; its physical-device incidence is unknown.

## Focused correction

The existing controller now handles a stationary single-finger touchend on its existing Close button directly. The matching touch must end within 10 CSS pixels of its start. Multi-touch, cancelled or displaced gestures do not issue this command. Preventing the compatibility click on that handled tap avoids a click passing through to the page underneath. The original mouse/keyboard click remains. All added listeners share the original AbortController and destruction path; no new controller or library is introduced.

The follow-up browser run passed the same 12 settled cases and **3/3 first-tap closes** immediately after the synthetic fling, with focus return, unchanged page URL and no page/network failures. Additional focused checks cover a moved finger on Close, ordinary mouse close and controller destruction. Reports retain their individual protocols and source SHA; no performance benchmark or physical-device certification is inferred.

## Retained limitations

- Real iOS/Safari and Android handset momentum, browser chrome, viewport and device-specific gesture behaviour remain unverified.
- Root text scaling and short-screen viewport tests do not establish native toolbar zoom success.
- The synthetic one-step fling is deliberately a stress gesture, not a statement that every real user produces the same event sequence.
- Existing accepted no-JavaScript/static reading and reduced-motion architecture are preserved. This targeted review adds no clinical information behind a mandatory gesture.

Before public promotion, repeat open → material-detail pan/fling → immediate Close on actual supported handsets, including short landscape screens and enlarged OS text, and record the device/browser versions. Until then retain the limitation rather than claiming handset certification.
