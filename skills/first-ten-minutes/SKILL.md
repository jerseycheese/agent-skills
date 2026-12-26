---
name: first-ten-minutes
description: >
  Audits what a new user hits first in a running app or game: where they get stuck, lose work, wait
  too long, or quit. Proves each problem, tries to disprove it, then files the survivors as issues.
  Works across several products at once. Trigger on: "first ten minutes audit", "where do new users
  get stuck", "audit the onboarding", "test the first run".
---

# First ten minutes

Open the running product the way a stranger would and find the few problems that would really hurt them. A short list of proven problems is a success. So is "nothing worth filing", as long as the report shows what was tested.

This isn't a persona run or a visual crawl. `playtest-personas` reports how different kinds of player feel about a game. `visual-crawl` checks how pages look. This skill hunts for harm: lost work, dead ends, false instructions, and failures that stick.

It never changes product code. It ends with issues and a report.

## 1. Set the scope

- **Targets.** Use the products the user named. With none named, use the repo you're in. Skip anything the user's instructions mark as archived, frozen or not theirs.
- **Base.** `git fetch`, then audit the tip of the integration branch (`develop` if it exists, else `main`). Note the commit for the report. Read the repo's agent instructions first.
- **Known items.** Find where earlier findings live: open and closed issues, plus any audit or playtest reports the user's instructions point to. Testers need those paths.
- **Room to work.** Check free disk space and machine load before you start. A checkout with its dependencies can take gigabytes, and several at once can fill a disk. If space is tight, run fewer targets at a time.

## 2. Set up a safe copy

For each target:

1. Make a detached scratch worktree of the base commit and install its dependencies there.
2. Give it a port nothing else uses.
3. Isolate its saved data **before the first launch**. A web app gets a fresh browser profile and its own local database. For a native app:
   - Find where it saves, from its docs or source. That's setup, so do it yourself and keep it out of the tester's blind pass.
   - Copy the user's real data folder somewhere safe, and list its files, logs included.
   - Point the app at a throwaway home or data folder. Some platforms ignore the usual override variables, so confirm this one honors yours with a harmless command first, such as printing its data path.
   - After the first launch, compare the real folder with your list. Any difference means stop, restore it and tell the user.
   - If you can't isolate it, don't launch it. Report the target as not tested.
4. Make an evidence folder outside the repo for scripts, logs and screenshots.

Run the build real users get. A dev server can hide or add screens, such as a setup prompt that only appears in production, so check a finding on the production build whenever the two could differ.

## 3. Send one tester per target

Use at most one subagent per target. With no subagents, play each target yourself.

Fill in [tester-brief.md](tester-brief.md) and hand it over in full, along with whatever is particular to this product: how to launch it, where its saves live, which paid services it calls, and what earlier runs already covered so the tester looks elsewhere.

Testers report to you. They don't file, fix or commit anything.

## 4. Prove it yourself

A tester's report is a claim. For each finding, before you keep it:

1. **Reproduce it yourself** from a clean state, with real clicks and keys. Read the tester's script before you reuse it, or write your own.
2. **Look at it.** Open the screenshot. A passing or failing script isn't enough for anything a user sees.
3. **Try to disprove it.** Could it come from headless mode, automation, a hidden tab, the dev server, or a busy machine? Is there a cue on screen the tester missed? Is there another way forward?
4. **Check that it's new.** Search open and closed issues with a few different words. A closed issue that has come back is a finding, so name the old one.
5. **Check that it's not deliberate.** Read the product docs and past rulings.

Drop whatever fails. Anything you couldn't reproduce is a guess: label it and don't file it. Keep at most five per target, ranked by harm.

| Harm | Example |
| --- | --- |
| Loses work | A refresh opens a new game, and the next save replaces the old one |
| Sticks | A failed first request is saved as if it had worked, so a retry never happens |
| Blocks | The error shows off screen, so the button looks dead |
| Misleads | A bad key is reported as a connection problem |
| Slows | The controls don't fit on a phone once the browser bars show |

## 5. File what survived

- One issue per finding, with the repo's own template and existing labels. Lead with who it hurts and how. Include numbered steps from a clean state, what you saw, the cause as `file:line`, and how to tell it's fixed.
- Two findings with one cause go in one issue.
- **Tell the user in chat and file nothing** when the finding exposes private data or a security hole, or when the repo has no remote.
- In a public repo, leave out private projects, local paths and personal details.

## 6. Clean up

Remove each worktree, and any copy of the user's data, as soon as its target is done, not at the end. Stop only the processes you started, by process ID. Then confirm it: no scratch worktrees left, and nothing listening on your ports. If something of the user's did change, say so in the report.

## 7. Report

1. The worst finding, in two or three sentences.
2. A table: finding, proof, impact, issue link with its title.
3. What you tested that was fine.
4. What you couldn't test, and why.
5. The one fix to do first, and the reason. Rank permanent loss and the most common path for new users above everything else.

Ask the user only about money, secrets, accounts or a real product decision.

## Rules

- **Blind first, source second.** Someone who has read the code sees what it means to do, not what it shows.
- **Come back after every failure.** Reload, close, reopen, retry. The worst first-run bugs often look fine until the second visit, because the failure got saved.
- **No paid calls and no real keys.** Test the no-key path, a made-up key with the request intercepted locally, and mocked replies.
- **Don't report a wait that a busy machine could explain.** Record the load beside every timing.
- **Keep it quiet.** Mute audio at launch, and never change the system volume.
