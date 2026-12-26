---
name: data-safety
description: >
  Audits whether an app or data folder can lose, corrupt or silently change its data, and proves
  that a restore really works on a scratch copy. Tries to disprove each finding, then files the
  survivors. Trigger on: "data safety audit", "can I lose data", "do my backups work", "test the
  restore".
---

# Data safety

Find out what a bad day would really cost: a dead disk, a bad import, a second tab, a restore done in a hurry. Prove each problem on a copy. A short list of proven problems is a success. So is "nothing worth filing", as long as the report shows what was tested.

It never changes product code or live data. It ends with issues and a report.

## 1. Set the scope

- **Targets.** Use what the user named. With nothing named, use the repo you're in. Put data that can't be rebuilt first.
- **What's about to change.** Ask what protects the data today, and whether that's going away. An app that replaces another one is safe only until the old one is switched off.
- **What's deliberate.** Some people keep every copy on one machine on purpose. If their notes don't say, ask once before you call it a finding, and write the answer down where the next audit will see it.
- **Base.** `git fetch`, then audit the tip of the integration branch. Note the commit.
- **Known items.** Find open and closed issues and earlier audit reports. Testers need those paths.

## 2. Set up a safe copy

1. Make a detached scratch worktree and install its dependencies there. If the dependency folder is a link to another checkout, remove the link first, because an install can empty the folder it points to.
2. Point the app at a scratch data folder. Prove that it uses it before the first write.
3. List the live files with sizes and times. Compare at the end.
4. Copy a live database with its own backup command, not `cp`, which misses recent writes.
5. Make an evidence folder outside the repo, and not in a temp folder: a restart empties those. Keep copies of real data out of it, and delete them as soon as the check is done.
6. Check disk space and machine load. Run fewer targets at once when either is tight.

## 3. Send one tester per target

Use at most one subagent per target. With none available, do it yourself. Fill in [tester-brief.md](tester-brief.md) and hand it over in full, with what's particular to this product. Testers report to you. They don't file, fix or commit.

## 4. Prove it yourself

A tester's report is a claim. For each finding, before you keep it:

1. **Read the script, then run it** from a clean state.
2. **Run the control.** The same steps without the fault must keep the data.
3. **Look at the data, not the message.** "Imported successfully" and exit 0 are claims too.
4. **Ask how likely it is.** A loss that needs a crash inside a few milliseconds goes in the report, not the tracker.
5. **Check that it's new and not deliberate.** Search issues with a few different words, and read the product docs.

Drop what fails. Label what you couldn't reproduce as a guess, and don't file it. Keep at most five per target, ranked by what's lost:

| Loss | Example |
| --- | --- |
| Everything | Every copy is on one disk |
| The way back | Pruning deletes the last good backup while new ones fail |
| False safety | The verify step passes on a backup with rows missing |
| Part of the data | A restore on a full disk says it worked and saves half |
| Recent work | An old tab overwrites what a newer one saved |

## 5. File what survived

- One issue per cause, with the repo's own template and labels. Say what is lost and when, then steps from a clean state, what you saw, the cause as `file:line`, and how to tell it's fixed. Ask for a test that restores.
- **Tell the user in chat and file nothing** when a finding exposes private data, or the repo has no remote.
- In a public repo, leave out private projects, local paths and personal details.
- Where to keep a second copy, or whether to have one, is the user's decision. Don't put it in an issue until they've made it.

## 6. Clean up

Delete copies of real data first. Then remove your worktrees and disk images, and stop your processes by process ID. Compare the live file list with the one you made at the start. If anything of the user's changed, say so.

## 7. Report

1. The worst finding, in two or three sentences.
2. The data map: each store, its newest copy, whether a copy is on another disk, and whether it can be rebuilt.
3. A table: finding, proof, impact, issue link with its title.
4. What held up, and what you couldn't test.
5. The one fix to do first, and why.

## Rules

- **A backup nobody restored is a guess.** Do the restore.
- **Restore in place, not only into an empty folder.** They fail in different ways.
- **Counts, not contents.** Report rows and match or no match, never the values.
- **Never load, stop or run the user's scheduled jobs.** Run the same code against scratch data.
