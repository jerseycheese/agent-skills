---
name: ci-fix-with-memory
description: >
  Automatically invoke when CI checks fail on a PR. Do NOT wait for the user to ask; invoke as
  soon as a CI failure is confirmed. Checks whether the PR caused the failure, and reads a per-repo
  known-issues log so failed fixes aren't retried. Trigger on: "CI is failing", "red checks", "GitHub Actions failed", "fix CI".
---

## When to invoke (auto-trigger)

Invoke automatically whenever:
- The user mentions CI is failing, red, or blocked
- `gh pr checks` shows a failure
- A push triggers a failed workflow run

Do NOT invoke for: local test failures (use `test-fix` instead), lint-only failures with an obvious single-line fix.

# Self-Healing CI Pipeline with Known-Issues Memory

## When to Use This Skill

Use this skill when:
- CI checks are failing on a PR
- You want to avoid repeating previously failed fix attempts
- You need systematic CI debugging with context preservation
- Multiple CI check types are failing (lint, tests, build, etc.)

## Critical Setup

The known-issues log lives outside the worktree, so it survives post-merge cleanup and is shared
by every worktree and session for the repo. It is local-only (never committed):

```
~/.agents/ci-known-issues/<repo>.md   # one file per repo, newest entry first
```

If it doesn't exist, create it now. Write the entry in Phase 3, before any fix, not at the end.

## Pipeline Steps

### Phase 1: Ingest Context (Before ANY Action)

1. **Read the known issues log**
   ```bash
   cat ~/.agents/ci-known-issues/<repo>.md
   ```

   This contains:
   - Failures seen before and whether a PR caused them
   - Approaches that have been tried and failed
   - Patterns to avoid
   - Environmental quirks

2. **Acknowledge context**
   Present a brief summary:
   ```markdown
   ## Context Loaded

   ### Known Failed Approaches
   [List from the log, or "none recorded"]

   ### Starting Investigation
   ```

### Phase 1b: Read the project's scripts

Before running anything, list the scripts the project defines (`scripts` in `package.json`, or the repo's equivalent such as a Makefile or `pyproject.toml`). Map lint, lint-fix, test, and build to the script that does each job. Script names differ between projects, so every command in this skill is an example. If a job has no matching script, skip that phase and say so in the report. Never run a script name you haven't confirmed exists.

### Phase 2: Get Current CI Status

1. **Fetch current CI check status**
   ```bash
   gh pr checks [PR_NUMBER]
   ```

2. **For each failing check, get its log**
   ```bash
   # Find the failing run's ID (the number in the check's URL, or from this list)
   gh run list --branch [BRANCH] --limit 5

   # Print only the failed steps' output
   gh run view [RUN_ID] --log-failed
   ```

3. **Triage: is this PR the cause?** Check these before touching code:
   - Job failed in under 10 s with no steps, or the annotation says "recent account payments have
     failed": billing. No code fix; run the checks locally and record that.
   - Same check red on the base branch (`gh run list --branch <base> --workflow <wf> -L 3 --json
     conclusion,headSha`): base-red (a new dependency advisory, a timeout on the base). One fix PR
     against the base; don't patch it in this PR. If that fix PR isn't opened in this run, file an
     issue for it now (search for an open one first) and put its URL on the log entry's `Tracked`
     line. A deferred fix with no issue is a note nobody picks up.
   - A screenshot diff on a page this diff changed: an expected baseline update, adopted the
     repo's way. A diff on a page it didn't touch, or a wait/locator timeout: rerun the failed job
     once (`gh run rerun <id> --failed`) and log it as flaky. If it fails again, treat it as real.
   - `Test timed out`: look for the file in the log first. A second timeout on the same file is
     not fixed by a bigger limit.

4. **Create TodoWrite checklist**
   ```
   - [ ] Fix lint failures
   - [ ] Fix TypeScript errors
   - [ ] Fix test failures
   - [ ] Fix build errors
   ```

### Phase 3: Cross-Reference Against Known Issues

For each failure:

1. **Check if this exact error was seen before**
   - Search the log for the error message

2. **If found**
   ```markdown
   Known Issue Detected

   Failure: [error message]
   Previously Tried: [approach from the log]
   Result: Failed

   Skipping this approach. Trying alternative: [different approach]
   ```

3. **If NOT found**
   ```markdown
   New failure detected: [error message]
   No prior attempts recorded.
   Proceeding with standard fix approach.
   ```

4. **Write the entry now**, before any fix, with the result marked "open"
   ```markdown
   ## [DATE] - [Issue Category]

   **Error**: [exact error message]
   **Cause**: [this PR | base-red | flaky | billing]
   **Attempted Fix**: [what will be tried]
   **Tracked**: [issue or PR URL, required for a deferred base-red fix]
   **Result**: open
   ```

### Phase 4: Fix Failures (Priority Order)

**Fix in this priority order:**

1. **Build failures first** (they may cascade to other failures)
2. **Lint failures second** (fix all in one pass)
3. **Test failures third** (individual tests, one at a time)
4. **Type errors fourth** (often caused by other fixes)

**For Each Failure Type:**

Script names below are examples. Substitute the project's own from Phase 1b, and skip any step it has no script for.

#### Lint Failures
```bash
# Get all lint errors
npm run lint 2>&1 | tee lint-errors.txt

# Apply fixes
npm run lint:fix
npm run lint:css:fix

# Verify
npm run lint && npm run lint:css
```

**Update checklist**: Mark lint item as done if passed

#### Test Failures
```bash
# Get the real failures: run the files CI named in its log (Phase 2),
# or the whole suite if the log doesn't name them
npm test -- [failing-test-files] 2>&1 | tee test-failures.txt

# Fix one test at a time
npm test -- [specific-test-file]

# Apply 3-attempt limit per test (use test-fix principles)
```

**Update checklist**: Mark each test as done when fixed

#### Build Failures
```bash
# Get build errors
npm run build 2>&1 | tee build-errors.txt

# Fix errors
[apply fixes]

# Verify
npm run build
```

**Update checklist**: Mark build as done if passed

### Phase 5: Dev Server Protection

**Critical checks before running tests:**

Find this checkout's dev-server port first: the dev server's entry in `.claude/launch.json`, the port in its dev script, or a `PORT` in its env. Don't assume 3000; in a worktree or another app, 3000 is usually someone else's server.

```bash
# PORT comes from the project (see above). No fallback: a guess reports the wrong server.
if [ -z "$PORT" ]; then
  echo "No dev-server port found for this checkout"
elif DEV_SERVER_PID=$(lsof -ti:"$PORT"); [ -n "$DEV_SERVER_PID" ]; then
  echo "Dev server running on port $PORT (PID: $DEV_SERVER_PID)"
  echo "Tests will use existing server"
else
  echo "No dev server on port $PORT"
  echo "Ask user: Should I start dev server?"
fi
```

**Never:**
- Kill the dev server
- Restart the dev server
- Run commands that interfere with its port

### Phase 6: Commit Safety

**Before committing, verify:**

```bash
# Check for merge conflict markers
git diff --check

# Check the changed lines for common mistakes
git diff -U0 | grep -E '^\+.*(<<<<<<<|>>>>>>>)' && echo "Merge conflicts found" || echo "No merge conflicts"
git diff -U0 | grep -E '^\+.*console\.log' && echo "Debug code found" || echo "No debug code"
git diff -U0 | grep -E '^\+.*debugger' && echo "Debugger statements found" || echo "No debugger"
```

**If all checks pass:**

```bash
git add -u
git commit -m "fix: resolve CI failures

[List of what was fixed]"

git push origin [BRANCH]
```

### Phase 7: Close the Log Entry

Set the result on each entry written in Phase 3. For a failed fix, add why:

```markdown
**Result**: Failed
**Why It Failed**: [explanation]
**Alternative Approach**: [what to try instead]
```

### Phase 8: Report Status

Present final summary:

```markdown
## CI Fix Pipeline Results

### Context Used
- Cross-referenced [N] known failed approaches
- Avoided repeating [specific approaches]

### Fixes Applied
- Fixed: [List of successful fixes]
- Failed: [List of failed fixes with reasons]
- Skipped: [List of skipped issues]

### Final CI Status
- **Lint**: [PASS/FAIL]
- **Type Check**: [PASS/FAIL]
- **Tests**: [PASS/FAIL - with count]
- **Build**: [PASS/FAIL]

### Memory Updated
- Added or closed [N] entries in the known-issues log

### Next Steps
[What user should do next]
```

## Example Known Issues Log Entry

```markdown
## 2025-01-15 - E2E Test Timeout

**Error**: `Timeout waiting for element: [data-testid="submit-button"]`
**Attempted Fix**: Added `page.waitForSelector('[data-testid="submit-button"]', { timeout: 10000 })`
**Result**: Failed - timeout still occurred
**Why It Failed**: Button exists but is covered by a loading overlay during test
**Alternative Approach**: Wait for overlay to disappear before clicking

---

## 2025-01-12 - Lint Rule Conflict

**Error**: `Unexpected var, use let or const instead (no-var)`
**Attempted Fix**: Ran `eslint --fix` to auto-convert var to let
**Result**: Failed - introduced scope bugs in loop
**Why It Failed**: var has function scope, let has block scope - not always safe to auto-convert
**Alternative Approach**: Manually review each var and decide let vs const based on reassignment

---
```

## Success Metrics

Track these outcomes:
- Number of repeat fix attempts avoided
- Time saved by checking known-issues log first
- Patterns discovered through known-issues tracking

## Notes

- Addresses context loss between sessions (cached state, unknown file locations)
- Prevents "merge-conflict-markers-left-in-files" class of errors
- Known-issues log becomes useful project documentation over time
