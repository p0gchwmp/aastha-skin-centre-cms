# Focused comparison implementation

Baseline: `58dd1322a3ffd8dd6fdcf860eb7d52eaa99a7449`. That engineering milestone and photography handoff remain accepted. No sitewide regression, previous 96-route audit, old artwork optimization or old photography workflow is repeated or revised.

E1's original settings/root, PNG, sixteen renditions and previous reports remain in place. E2 occupies a separate private artifact root and uses the same 4:3 dimensions, width ladder, AVIF/WebP quality settings, preload/picture markup and existing inspector. The old builder is not run. The E1 reference copy in the compact comparison is byte-for-byte, not re-encoded.

`STUDIO_V4_CYSTIC_CANDIDATE` and `STUDIO_V4_CYSTIC_LAYOUT` are operator settings only. Defaults remain E1/A. The two new dedicated settings modules select E2/A and E2/B on loopback ports 8921/8922. They inherit all accepted default-off/private-host gates. Queries cannot choose a candidate, layout or public media. No production setting, CMS record, media association, title, clinical paragraph, metadata or schema changes.

The shared figure template receives optional comparison data attributes; other page-art studies have no such attributes. New CSS targets those attributes only. Layout B applies its columns at widths above 1100px and retains the existing stacked phone/tablet order. It uses object-fit contain and reserves the complete 4:3 frame. No readable text overlays the art, no new JS/library or controller is added, and the accepted inspection, Pause and reduced-motion paths retain ownership.

Focused evidence covers only the changed image/opening: actual A/B browser captures, full opening views, 390/320px reading order, desktop first-viewport bounds, responsive rendition selection, accessibility scans, short-screen E2-title inspection, keyboard/Escape/focus return, reduced motion, no-JavaScript reading, and cold Lighthouse measurements. The one-article source check compares its clinical introduction/body, metadata/schema and guide destinations across E1/A and E2/A/B. E1 hashes and the unchanged photography handoff are verified without restarting their engineering audits. Native toolbar zoom and physical handsets remain UNVERIFIED.

Run private alternatives from the existing accepted local fixture/dependencies:

```powershell
python manage.py runserver 127.0.0.1:8921 --settings=tools.studio_v4_cystic_comparison_a_settings --noreload
python manage.py runserver 127.0.0.1:8922 --settings=tools.studio_v4_cystic_comparison_b_settings --noreload
```

Each requires `AASTHA_EDITORIAL_V37=1` and the private artwork folder at its recorded path. No new fixture, production database, Render, staging or deployment is needed. The compact ZIP is a standalone comparison board with originals, renditions, actual screenshots, critique, measurements, exact source patch and changed source files; it is not a duplicate full-site distribution. Stop for final owner creative selection.
