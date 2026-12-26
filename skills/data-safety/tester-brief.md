# Tester brief: data safety

Copy this into the subagent's prompt. Replace every `<placeholder>`, and add what's particular to the product at the end.

---

Can `<product>` lose, corrupt or silently change the user's data, and does a restore really work? Find the few problems that would really hurt, and prove each one on a scratch copy. Report at most five. "Nothing worth filing" is a good answer if you show what you tested.

**Your copy:** `<worktree>`, on port `<port>`. Read its agent instructions first.
**Scratch data folder:** `<path>`, set with `<variable or option>`.
**Live data, read-only:** `<paths>`.
**Evidence folder:** `<path>`. Scripts, logs and screenshots with made-up data go there, not in the repo.

## How to test

1. **Map the data first.** For every store the product owns (database, browser storage, files, exports): where it lives, what writes it, how many writers there can be at once, what copies exist, how old the newest copy is, and whether any copy is on another disk or machine. Say which data can be rebuilt from a source and which can't.
2. **Restore for real.** Take the newest backup or export as the user would have it. In an empty scratch home, follow the documented restore steps word for word. Then compare the result with the original: row or item counts per table or type, totals, newest record, settings. A backup job that says "ok", or a verify command that opens the file, isn't a restore. If no steps are written down, that's a result.
   - Then restore **in place**, the way a worried user would: over an existing, newer, damaged store, with the app running and with it stopped. A restore that works in an empty folder can still do nothing here, for example when a leftover write-ahead log is replayed over the restored file.
   - List what the restore doesn't bring back.
   - Check that the verify step can fail: give it a truncated copy, an empty one, one with rows deleted, and an old one.
   - Break the source, then keep the backup job running: a missing store, an empty one, a damaged one. Move the clock past the retention window. Is the last good copy still there?
3. **Interrupt the writes.** Kill the process (`kill -9`, your own process only) in the middle of a save, import, migration and backup. Start it again. Is the data whole, half-written, or counted twice?
4. **Repeat and overlap.** Run each import, sync and job twice, and two at once. Open two tabs or windows, change the same thing in both, and close the newer one first. Check every store, since a guard often covers only one of them.
5. **Feed it bad input.** Truncated file, wrong format, old version, duplicate ids, empty file, and storage that is really full (put the data on a small disk image and fill it). A refused import must leave the old data untouched. Don't trust the success message: reload, then look at every store.
6. **Try the destructive actions.** Delete, clear, reset, overwrite, restore over existing data. Does it say what will go, and can it be undone?
7. **Look for silent change.** Compare totals before and after each step. An error nobody sees is worse than a crash.
8. Read the source to explain what you saw, then try hard to disprove each finding.

## Limits

- **Never open live data for writing.** Copy it first, and work on the copy. Copy a live SQLite database with `sqlite3 "file:<path>?mode=ro" ".backup '<scratch>'"`, not `cp`: `cp` misses the write-ahead log. Take a file list with sizes and times before and after, and confirm that you changed nothing.
- Point the product at a scratch data folder, and prove that it honors the setting before the first write.
- Prefer made-up data. Use a copy of real data only for the restore check, and report counts and match or no match, never the values. Don't put real data in the evidence folder; delete the copy when you finish.
- Change no product code, git history, issues, schedules or settings. File nothing. Never load or unload a scheduled job.
- Never read secrets. Send nothing to an outside service. Block outside calls, or run without keys.
- Use only your own ports and browser profile. Stop what you started, by process ID, and nothing else. Don't start other agents. Mute all audio.

## Known items

Don't report these again: open and closed issues (`<search command>`), earlier reports in `<paths>`, and choices the product docs make on purpose. If a closed issue has come back, that's a finding.

## Report back, in under 900 words

1. The data map, as a table: store, writers, newest copy, copy on another disk (yes/no), can be rebuilt (yes/no).
2. The restore result: steps followed, counts compared, what didn't come back.
3. Each finding: the claim in one line and what is lost; numbered steps from a clean state and a script path; what you saw; the cause as `file:line`; how you tried to disprove it; duplicate search words and nearest issue.
4. Guesses you couldn't reproduce, labeled.
5. What held up, and what you couldn't test and why.

## About this product

`<where it stores data, which jobs touch it, paid or live services to block, what earlier runs covered>`
