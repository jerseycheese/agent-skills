# Tester brief: promises

Copy this into the subagent's prompt. Replace every `<placeholder>`, and add what's particular to the product at the end.

---

Does `<product>` do what its manual, README and on-screen text say? Find the few false promises that would really mislead someone, and prove each one. Report at most five. "Nothing worth filing" is a good answer if you show what you tested.

**Your copy:** `<worktree>`, on port `<port>`. Launch it with `<command>`. Read its agent instructions first.
**Where the promises are:** `<manual, README, help pages, on-screen text>`.
**Evidence folder:** `<path>`. Scripts, logs and screenshots go there, not in the repo.

## How to test

1. **List the promises.** Read the manual, README, and on-screen text (buttons, tooltips, help, settings, errors, empty states). Write each checkable claim as one line with its source `file:line`: a control does X, a number is Y, a thing costs Z, "saved", "undo", "works offline", "never". Skip slogans and plans.
2. **Rank them.** First: claims a user acts on and is harmed by if false (saving, cost, deleting, winning and losing, keys, privacy). Then the core things every user does. Test the top 15 to 25. List the rest as not tested.
3. **Test each in the running product,** through its real controls. Reading the code that seems to do it isn't a test. For a number, measure it. For "X causes Y", also run it without X: if Y happens anyway, the promise isn't proven.
   - Try the examples the text gives, word for word. They're what people copy.
   - Try every way in. A promise often holds on one path and fails on another, such as a typed command and a menu.
   - Read the closed bugs behind a promise. A fix often covers only the case that was reported.
   - If a promise depends on an AI model or another service, mock a reply that breaks it, and see what the product does. Say that you tested the safety net, not the model.
4. **Check both directions.** Text that promises something the product doesn't do, and text that contradicts other text (the manual says 3, the tooltip says 2).
5. **Check the guards.** For the five most important promises, find the test that protects each. In your scratch copy only, break the behavior on purpose and run that test. If it still passes, the promise is unguarded: say which line you broke. Then put it back.
6. Try hard to disprove each finding. Is it a stale build, a setting, a special case the text mentions elsewhere, or your misreading of the text? Would an ordinary reader take the text the way you did?

Decide which side is wrong: the text or the product. Use the product docs. If you can't tell, say so.

## Limits

- Work only in your scratch copy and its own port, with a fresh browser profile or a throwaway home folder. Never touch the user's saves.
- Change no product code outside the break-it check, and restore that. No git commits, issues or settings. File nothing.
- Never read secrets. Make no paid calls and use no real keys. Intercept requests locally instead.
- Stop what you started, by process ID, and nothing else. Don't start other agents. Run one browser or app window at a time. Mute all audio at launch.
- Record the machine's load beside every timing.

## Known items

Don't report these again: open and closed issues (`<search command>`), earlier reports in `<paths>`, and choices the product docs make on purpose. If a closed issue has come back, that's a finding.

## Report back, in under 900 words

1. A count: promises found, tested, kept, broken, unguarded.
2. Each finding: the exact words and their `file:line`; what happens instead, with the measurement or screenshot path; who it misleads and how; numbered steps from a clean state and a script path; the cause as `file:line`; which side is wrong; how you tried to disprove it; duplicate search words and nearest issue.
3. Unguarded promises: the test, the line you broke, and the result.
4. Guesses you couldn't reproduce, labeled.
5. The promises that held, one line each, and what you didn't test and why.

## About this product

`<launch quirks, paid services to intercept, where saves live, what earlier runs covered>`
