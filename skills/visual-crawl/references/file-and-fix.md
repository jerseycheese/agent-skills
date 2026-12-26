# File and fix the findings

A crawl ends at a report. Use this when the user wants the findings filed as GitHub issues, or wants fix PRs for the mechanical ones. It also covers unattended runs.

## Before you start

- `gh` is authenticated for the target repo.
- The crawl in `SKILL.md` ran in full. Don't shortcut it, because the randomization is what covers new ground each run.
- **Every capture passed the target-identity guard.** Nobody watches the screenshots in an unattended run, so a drift to the wrong tab would file issues against the wrong app. Abort on a mismatch.
- You have the screenshot directory (`/tmp/visual-crawl-TIMESTAMP/`) and the findings report, grouped by severity.

## 1. Triage

Map every finding to an action. The crawl's severity buckets already do most of the sorting:

| Severity | Action |
|---|---|
| Critical | File its own issue, label `bug`, flag it in the handoff as needs-attention-now. Do **not** auto-fix — Critical means broken functionality, which needs a human call. |
| Major | File its own issue with before/after screenshots. Eligible for an auto fix PR **only** if it's a mechanical design-system fix (see step 3). |
| Minor / Cosmetic / Observation | Batch into a single roll-up issue, one checkbox per item. Don't spam one issue per cosmetic nit. |
| Design System Alignment | Fold into the roll-up issue unless it's a Major (e.g. bespoke UI where a canonical component exists at the wrong breakpoint). |

If a run turns up zero Major+ findings, skip steps 2 and 3 and just post the roll-up (or note a clean run in the handoff). Don't open empty issues.

## 2. File issues

For each Major+ finding, create an issue. Reuse the `gh issue create` pattern and pick from **existing** labels (`gh label list`) — never invent new ones.

Commit the evidence screenshot to `github-screenshots/<topic>/` before generating its URL (see the `github-screenshot` skill's directory convention) — the link only resolves once the commit holding the file is pushed. If the finding isn't tied to a fix branch (e.g. it's going straight into a roll-up issue with no PR), push it on its own small branch rather than reusing an unrelated one.

```bash
# Get a renderable screenshot URL (see the github-screenshot skill):
# https://github.com/<owner>/<repo>/blob/<sha>/<path>?raw=true, pinned to the pushed commit
gh issue create \
  --title "Visual: <page> @ <breakpoint> — <one-line symptom>" \
  --label "<existing-label>" \
  --body "$(cat <<'EOF'
## What

<symptom> on <page> at <breakpoint>.

## Screenshot

<image markdown built per the github-screenshot skill>

## Where to look

<component / selector / file the crawl implicated>

## Severity

Major — <layout break / token violation / a11y failure>

Found by a visual crawl (run <timestamp>).
EOF
)"
```

For an interactive-state finding (hover/focus/active contrast failure, e.g. text vanishing on hover), the proof is the `getComputedStyle()` diff from the crawl's "Interactive states" check (before/after values for the colliding property), not a `forcePseudoState` screenshot — that pseudo-state doesn't render in `bdg dom screenshot`. If you want a visual alongside it, capture a REAL hover per that same section and confirm `el.matches(':hover')` before shooting.

Roll-up issue for the small stuff: one issue titled `Visual polish backlog — <date>`, body is a checklist (`- [ ] <page> @ <bp>: <nit>`), each line linking its screenshot.

Capture every issue number — the handoff lists them.

## 3. Optional fix PRs (mechanical only)

Only open a PR when the fix is unambiguous and mechanical — the kind `ds-guard` already pattern-matches: a hardcoded color/spacing/font value that should be a design token, a raw `<button>` that should be the canonical `Button`. Anything requiring a judgment call (layout restructure, "is this the right component", responsive redesign) stays an issue, not a PR.

For each eligible fix:
1. Branch off the synced base (`develop` if it exists, else `main`).
2. Apply the token/component swap. Run `ds-guard` on the diff to confirm it's on-system.
3. Verify in-browser at the breakpoint that exposed it — screenshot before/after.
4. Run the project's lint + tests (don't mask exit codes; check `$?`).
5. Open a PR with the repo's PR template filled in (`.github/PULL_REQUEST_TEMPLATE.md`), linking the issue it closes. Drive CI green. After it merges, run `post-merge`.

Keep PRs one-finding-each so they stay reviewable and revertable. Don't batch unrelated fixes.

## 4. Handoff report

End with a single summary:

```markdown
# Visual QA — <project> — <date>

Run ID: <timestamp> · Pages: <list> · Breakpoints: <list>

## Filed
- #<n> Critical — <symptom> (needs attention)
- #<n> Major — <symptom>
- #<n> Visual polish backlog (<count> items)

## Fix PRs
- #<pr> — <fix>, CI <green/pending>, closes #<issue>

## Clean
- <areas that passed with no findings>
```

## Scheduling

This can run unattended, but scheduling lives outside the skill. Use your agent's own scheduler (e.g. "crawl the app and file issues, daily at 9am"). For an unattended run, confirm the dev server and route list up front in the scheduled prompt, since there's no one to ask mid-run.

## Out of scope

No baseline screenshot diffing. The crawl finds issues with computed-style checks, overflow detection and visual inspection, so there's no baseline store to keep.

## Gotchas

- Read screenshots with the `Read` tool before filing — don't file an issue off a programmatic check alone; confirm the bug is real and visible.
- A "finding" from a heuristic check (e.g. a hardcoded inline style) isn't always a bug. Verify it actually looks wrong before spending an issue on it.
- Never auto-fix a Critical. Broken functionality needs a human decision, not a token swap.
