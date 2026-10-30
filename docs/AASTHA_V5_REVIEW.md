# V5 local review handoff — 31 October 2026

## Scope and decision

Cover, native-scroll care-line transition, opening two-step concern guide and
supporting contact links only. Branch `codex/aastha-art-direction-v5` descends
from V4 `462beb0` via preservation checkpoint `50280bb`.

No push, deployment, hosting/DNS change or production database access. All old
prototypes remain in source and are linked from V5's comparison disclosure.
The existing local DB/media were not used for QA; a separate disposable public
seed lives under `audit-artifacts/v5-runtime/`, excluded from the review archive.

Open [V5](http://127.0.0.1:8005/?prototype=v5). The portable review is
`audit-artifacts/v5-review/index.html`; its zip is adjacent. It contains matched
original concept, Living Skin, V3, V4 A/B/C comparisons; V5 desktop/tablet/mobile,
concern states, reduced motion, no-JS and dark-system captures; WebM interaction;
source manifest and hashes; exact Git/evidence record and technical logs.

## Deliberate correction passes

The initial render inherited the old global serif and revealed a tablet caption
collision. The first correction restored the intended Manrope hierarchy and
recomposed the tablet invitation. The independent finish review then found the
care line crossing the heading during transformation and a pointer-focus reset
that could move targets before click. Both were fixed and recaptured. Persistent
arrows, more readable qualifications and a closer portrait/name composition
addressed the review's discoverability and physician-identity findings.

Hallmark's dark-system render also exposed inherited pale body text against V5's
light background. V5 now defines local paper/ink/muted tokens; dark-system cases
are included rather than suppressing the contrast check. Thresholds are unchanged.

The independent reviewer scored four material findings resolved and originality
partial. Verdict: **ship the local review package only**; motion approved at that
scope. V5 is clearer than V4. The requested leap in originality over the original
concept remains an owner/ChatGPT creative decision, not a claim made by this task.

## Verification boundaries

Read `verification.json`, `technical-verification.json` and the linked logs in the
package for results bound to the final source SHA. No production-readiness claim.

The first rollback suite attempted 270 tests with the new local review settings.
It reported 10 failures and one error, all in host/robots cases returning 400:
the review settings initially excluded the simulated public/Render hostnames.
That was a test-environment error. The settings now match quality.py's allowed
test hosts, while runserver remains bound to loopback. Preserve the failed log;
do not misreport that attempt as green. A corrected run is recorded separately.

Existing mobile Lighthouse LCP near 5 seconds remains open. This work does not
claim the 2.5-second release target, all-route performance, physical phone QA,
full WCAG certification or deployment readiness. Automated axe incomplete checks
are retained. The shared shell still carries accumulated CSS/JS and an unused
serif preload on V5; no speculative performance rewrite was performed.

Current environment is Python 3.14.6, Django 6.0.7, Wagtail 7.4.2; CI requests
Python 3.13. Frontend lock pins Node 22.12.0, Vite 8.2.2, React 19.2.0 and Motion
13.4.0. The existing Actions workflow watches staging/QA branches, not this local
branch. The frontend build is a local check, not a new GitHub Actions green run.

## Local restart

From the repository root in PowerShell:

```powershell
$env:DJANGO_SETTINGS_MODULE='tools.v5_review_settings'
$env:AASTHA_EDITORIAL_V37='1'
.venv/Scripts/python.exe manage.py migrate --noinput
.venv/Scripts/python.exe manage.py initialize_cms
npm --prefix frontend run build
.venv/Scripts/python.exe manage.py runserver 127.0.0.1:8005 --noreload
```

`initialize_cms` writes only the disposable review database under these settings.
Do not run it against a live database. The review settings never import local.py.
The loopback flag-off smoke server uses port 8006 and flag `0`.

## Approval stop

Review the actual cover, transition and guide states with the creative lead.
Do not build the remaining homepage, promote a design system, push or deploy.
A new approved daylight physician/practice shoot would materially improve the
next phase; the present low-resolution portrait has not been synthesized.
