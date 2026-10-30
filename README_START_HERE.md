# Aastha 2.0 — Antigravity Design Command Center

This package adds **project-specific guidance only** to the existing Django/Wagtail CMS. It does not contain third-party skill code, a new website, runtime dependencies, or deployment configuration.

## Installation (Windows)
1. **Verify migration first.** Use the existing copied local repo, usually `C:\Projects\aastha-skin-centre-cms`, not a fresh GitHub clone. The latest OmniRush Git commits may be local only. Keep the original OmniRush folder untouched.
2. Ensure the current project has its original `AGENTS.md`, `docs/AASTHA_2_0_PROGRESS.md` and `.git` folder. Check `git status` before changing anything.
3. Unzip **the contents of this package** into the repository root, preserving the included `docs/` and `.agents/` relative paths. Merge folders; **do not replace the root `AGENTS.md`** or any existing same-named files without inspection.
4. In Antigravity IDE, open that local repository and review its **Customizations → Rules / Skills**. The included project rule should be discovered from `.agents/rules/`, and the custom review skill from `.agents/skills/`. Restart/reopen the agent chat if they do not appear.
5. Read `docs/AASTHA_REFERENCE_ATLAS.md` and submit the bootstrap prompt provided in ChatGPT.

## Distinguish three integrations
- **Our own design system and references:** Provided here. This is the primary, permanent project source of truth for creative decisions.
- **Impeccable:** Optional external design skill. Install *project-locally* only after inspecting its official instructions, choosing the Antigravity provider and disabling any unapproved hooks; see https://github.com/pbakaus/impeccable. The current upstream README describes a Google Antigravity adapter. Do not copy unavailable generated `dist/` paths from a source checkout blindly.
- **Hallmark:** Optional external skill. The upstream repository has `skills/hallmark/SKILL.md` plus `references/` and `scripts/`. Antigravity understands `SKILL.md` when placed under `.agents/skills/<name>/`; manually copying the entire skill folder is a candidate, but inspect for scripts and environment assumptions before executing them. See https://github.com/Nutlope/hallmark. Do not install global tools or browser extensions without owner approval.

## Review contract
- The new assistant must inspect the **real rendered** local and reference websites, not merely read their names.
- Start from a safe branch/checkpoint; create two visually distinct, reviewable prototype directions; preserve URLs, data, clinic facts and functions.
- The human owner and ChatGPT prompt lead must select a direction before the full homepage is replaced.
- **No push, staging/production changes, database reset, or unsafe external tooling without approval.**
