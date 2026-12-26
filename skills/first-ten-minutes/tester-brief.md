# Tester brief

Copy this into the subagent's prompt. Replace every `<placeholder>`, and add what's particular to the product at the end.

---

You're opening `<product>` for the first time. In the first ten minutes, where does a new user get stuck, lose work, wait too long, or quit? Find the few problems that would really hurt them, and prove each one. Report at most five. Two solid findings beat five weak ones, and "nothing worth filing" is a good answer if you show what you tested.

**Your copy:** `<worktree>`, on port `<port>`. Launch it with `<command>`. Read its agent instructions first, for how to run it only.
**Its saved data lives in:** `<isolated location>`. The user's real data is in `<real location>`. Never open or change it.
**Evidence folder:** `<path>`. Scripts, logs and screenshots go there, not in the repo.

## How to test

1. Play as a new user, with empty storage, through the real interface. Use only what's on screen. Don't open the manual or the source until the first pass is done.
2. Look at your own screenshots. Keep a timeline in clicks and seconds: first useful action, first success, first dead end, first failure.
3. Cover each of these:
   - first load, the first instruction and the first action
   - the first mistake, and how you recover from it
   - every first request that can fail: no key, a bad key, a rate limit, a server error, a slow reply
   - reload, then close and come back, both after success and after each failure
   - saving, loading, and starting over on top of existing work
   - a small laptop window (1280x720)
   - a phone, if the product claims phones, at the height left once the browser bars show (about 390x664)
4. Look for lost progress, dead ends, errors with no way forward, controls or messages off screen, false instructions, silent waits, and a first run that can't go well.
5. Now read the source, to explain what you saw.
6. Try hard to disprove each finding. Repeat it from a clean state with real clicks and keys. Look for a cue you missed. Rule out headless mode, automation, a hidden tab, the dev server and machine load.

## Known items

Don't report these again: open and closed issues (`<search command>`), earlier reports in `<paths>`, and choices the product docs make on purpose. If a closed issue has come back, that's a finding, so name it.

## Limits

- Change no product code, git history, issues or settings. File nothing.
- Never read secret files. Make no paid calls and use no real keys. Intercept requests locally instead.
- Send nothing to an outside service.
- Mute all audio at launch.
- Use only your own port and your own browser profile. Run at most two browsers or app windows at once.
- Record the machine's load beside every timing.
- Stop everything you started, by process ID. Don't stop anything else.
- Don't start other agents.

## Report back, in under 900 words

1. The timeline of the first run.
2. Each finding:
   - the claim in one line, who it hurts and how
   - numbered steps from a clean state, and the path to a script that repeats them
   - what you saw: exact words, numbers, screenshot path
   - the cause, as `file:line`
   - how you tried to disprove it
   - the words you searched for duplicates, and the nearest issue
3. Guesses you couldn't reproduce, labeled as guesses.
4. What you tested that was fine, and what you couldn't test and why.

## About this product

`<launch quirks, paid services it calls, what earlier runs already covered>`
