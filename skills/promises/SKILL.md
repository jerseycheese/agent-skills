---
name: promises
description: >
  Checks that a product does what its manual, README and on-screen text say. Tests the claims people
  rely on most in the running product, checks that a test guards them, then files what's false.
  Trigger on: "promises audit", "does the app do what the manual says", "is the manual true",
  "check our claims".
---

# Promises

Every manual line, tooltip and button label is a promise. Find the few that are false and would mislead someone. A short list of proven problems is a success. So is "nothing worth filing", as long as the report shows what was tested.

`doc-rot` compares docs with the code. This skill compares the words with what the running product does, and the fault can be on either side. It never changes product code. It ends with issues and a report.

## 1. Set the scope

- **Targets.** Use the products the user named. With none named, use the repo you're in.
- **Base.** `git fetch`, then audit the tip of the integration branch. Note the commit, and read the repo's agent instructions.
- **Known items.** Find open and closed issues and earlier audit reports. Testers need those paths.
- **Room to work.** Check free disk space and machine load. Two or three products at once is plenty on one machine.

## 2. Set up a safe copy

For each target, make a detached scratch worktree with its own dependencies and a port nothing else uses. Isolate saved data before the first launch: a fresh browser profile, or a throwaway home folder that you've proved the app uses. Make an evidence folder outside the repo, and not in a temp folder: a restart empties those, and the scripts go with it.

## 3. Send one tester per target

Use at most one subagent per target. With none available, do it yourself. Fill in [tester-brief.md](tester-brief.md) and hand it over in full, with what's particular to this product. Testers report to you. They don't file, fix or commit.

## 4. Prove it yourself

A tester's report is a claim. For each finding, before you keep it:

1. **Read the words in place.** Read the whole section, not the quoted line. Would an ordinary reader take it that way?
2. **Repeat it** in the running product from a clean state. Look at the screenshot.
3. **Run the control.** If the text says X causes Y, check that Y doesn't happen without X, and that the check can pass.
4. **Decide which side is wrong.** If the behavior was chosen on purpose, the text is the bug, and that's a small fix.
5. **Check that it's new.** Search open and closed issues. An older fix that covers only one path is a finding, so name it.

Drop what fails. Label what you couldn't reproduce as a guess, and don't file it. Keep at most five per target, ranked by harm:

| Harm | Example |
| --- | --- |
| Safety | An excluded food is served with no warning |
| Costs something | The list leaves out an item the recipe needs |
| Punishes trust | A phrase the manual calls safe starts a fight |
| Hides information | The last screen leaves out what it says it shows |
| Wrong text | The manual gives a limit the product changed on purpose |

## 5. File what survived

- One issue per finding, with the repo's own template and labels. Quote the exact words, then say what happens instead. Add steps from a clean state, the cause as `file:line`, and how to tell it's fixed.
- An unguarded promise goes in the issue for that promise, as a test to add. If the promise holds, put the unguarded ones in one issue per repo, and only when breaking them would hurt.
- Say so when a mock stood in for a model or a service.
- **Tell the user in chat and file nothing** when a finding exposes private data or a security hole, or the repo has no remote.
- In a public repo, leave out private projects, local paths and personal details.

## 6. Clean up

Remove each worktree as soon as its target is done. Stop only the processes you started, by process ID. Confirm that nothing is left on your ports and that the user's saves didn't change.

## 7. Report

1. The worst broken promise, in two or three sentences.
2. A table: the words, what really happens, impact, issue link with its title.
3. Counts per target: promises tested, kept, broken, unguarded.
4. What you didn't test, and why.
5. The one fix to do first, and why.

## Rules

- **Test the behavior, not the code that seems to do it.**
- **Measure numbers.** For anything random, use enough runs to tell the claim from luck, and give the count.
- **A test that can't fail guards nothing.** Break the behavior in the scratch copy and run it. Run the full suite before you call a promise unguarded, because the test may live somewhere you didn't look.
- **No paid calls and no real keys.** Mute audio at launch, and never change the system volume.
