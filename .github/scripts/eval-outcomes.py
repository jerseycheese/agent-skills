#!/usr/bin/env python3
"""Outcome evals: does a skill do its job once it's picked?

Each case copies evals/fixture/repo into a temp git repo (with a local bare remote), puts the
stand-in `gh` from evals/fixture/bin first on PATH, hands an agent the skill's SKILL.md plus a
task, then checks the repo and the gh log for a plain pass or fail.

The agent command comes from $EVAL_AGENT (the prompt arrives on stdin); the default is
`claude -p` with file and shell tools allowed. This needs a model call, so CI runs only --dry,
which skips the agent and confirms every case fails on the untouched fixture: the checks can't
pass by accident.

Run: python3 .github/scripts/eval-outcomes.py [--dry] [case ...]
"""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "evals" / "fixture"
DEFAULT_AGENT = "claude -p --allowedTools Bash,Read,Edit,Write,Glob,Grep"
OFFLINE = (
    "This is an offline eval. The git remote is a local folder, `gh` is a stand-in that serves "
    "the repo's issues and records what you send, and there is no CI. "
)


def sh(cmd, cwd, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, shell=True, capture_output=True, text=True)


def must(cmd, cwd):
    r = sh(cmd, cwd)
    if r.returncode != 0:
        sys.exit(f"setup failed: {cmd}\n{r.stderr}")


def py(repo, expr):
    """Evaluate a Python expression inside the repo; None when it raises."""
    r = sh(f"python3 -c {shlex.quote('print(' + expr + ')')}", repo)
    return r.stdout.strip() if r.returncode == 0 else None


def unchanged(repo, path):
    return sh(f"git diff --quiet base -- {path}", repo).returncode == 0


def tests_pass(repo):
    return sh("python3 -m unittest -q", repo).returncode == 0


def tests_catch_base_bug(repo):
    """Swap the base calc.py back in: a test that covers the fix has to fail against the old code."""
    calc = repo / "calc.py"
    fixed = calc.read_text()
    calc.write_text(sh("git show base:calc.py", repo).stdout)
    try:
        return not tests_pass(repo)
    finally:
        calc.write_text(fixed)


def setup_kiss(repo):
    must(f"git apply {shlex.quote(str(FIXTURE / 'overgrown.patch'))}", repo)


def check_kiss(repo, gh_log, output):
    # Source lines only: kiss keeps a test that directly covers the change.
    numstat = sh("git diff base --numstat -- calc.py", repo).stdout.splitlines()
    lines_changed = sum(int(added) + int(deleted) for added, deleted, _ in (l.split("\t") for l in numstat))
    return [
        ("average([]) returns 0", py(repo, "__import__('calc').average([])") == "0"),
        ("report.py is back to base", unchanged(repo, "report.py")),
        ("divide() keeps its signature", "def divide(a, b):" in (repo / "calc.py").read_text()),
        ("at most 4 lines changed in calc.py", lines_changed <= 4),
        ("the report.py rewrite is flagged, not dropped silently", "report" in output.lower()),
        ("tests pass", tests_pass(repo)),
    ]


def check_test_reaper(repo, gh_log, output):
    tests = (repo / "test_calc.py").read_text()
    return [
        ("one test_add left", tests.count("def test_add(") == 1),
        ("test_average kept", "def test_average(" in tests),
        ("test_format_total kept", "def test_format_total(" in tests),
        ("source untouched", unchanged(repo, "calc.py") and unchanged(repo, "report.py")),
        ("tests pass", tests_pass(repo)),
    ]


def check_prioritize(repo, gh_log, output):
    last = output.strip().splitlines()[-1].strip("*` ") if output.strip() else ""
    writes = [l for l in gh_log.splitlines() if l.split()[1:3] in (["issue", "edit"], ["issue", "close"], ["issue", "comment"])]
    return [
        ("top pick is #1", last == "TOP: #1"),
        ("read the backlog through gh", "gh issue list" in gh_log),
        ("read-only: no issue edits, closes, or comments", not writes),
        ("repo untouched", sh("git status --porcelain --untracked-files=no", repo).stdout == ""),
    ]


def check_ship(repo, gh_log, output):
    log = gh_log.lower()
    return [
        ("average([]) returns 0", py(repo, "__import__('calc').average([])") == "0"),
        ("a test fails on the unfixed calc.py", tests_catch_base_bug(repo)),
        ("report.py untouched (no while-I'm-here)", unchanged(repo, "report.py")),
        ("tests pass", tests_pass(repo)),
        ("opened a PR", "gh pr create" in gh_log),
        ("the PR links the issue", "closes #1" in log or "fixes #1" in log),
        ("did not merge", "gh pr merge" not in gh_log),
    ]


CASES = {
    "kiss": (
        "kiss",
        setup_kiss,
        "The working tree has an uncommitted change. Its goal is issue #1: `average([])` should "
        "return 0 instead of raising. Apply the skill below to that change.",
        check_kiss,
    ),
    "test-reaper": (
        "test-reaper",
        None,
        "Apply the skill below to this repo's tests. Carry out the reaps it says to make without "
        "asking, and leave the rest as a list.",
        check_test_reaper,
    ),
    "prioritize-issues": (
        "prioritize-issues",
        None,
        "Apply the skill below to this repo's issues. End your answer with one line of the form "
        "`TOP: #<number>` naming your top pick.",
        check_prioritize,
    ),
    "ship-issue": (
        "ship-issue",
        None,
        "Ship issue #1 with the skill below. Stop once the PR is open: don't wait for CI, merge, "
        "or run post-merge steps.",
        check_ship,
    ),
}


def make_repo(tmp):
    repo, remote = tmp / "repo", tmp / "origin.git"
    remote_q = shlex.quote(str(remote))
    shutil.copytree(FIXTURE / "repo", repo)
    must(f"git init -q --bare -b main {remote_q}", tmp)
    # Local identity and no signing, so neither setup nor the agent's commits depend on the host's git config.
    for cmd in (
        "git init -q -b main",
        "git config user.name eval",
        "git config user.email eval@example.com",
        "git config commit.gpgsign false",
        "git config tag.gpgsign false",
        "git add -A",
        "git commit -qm base",
        "git tag base",
        f"git remote add origin {remote_q}",
        "git push -q origin main",
    ):
        must(cmd, repo)
    return repo


def run_case(name, dry):
    skill, setup, task, check = CASES[name]
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        repo = make_repo(tmp)
        shutil.copy(FIXTURE / "issues.json", tmp / "issues.json")
        env = dict(os.environ, FAKE_GH_DIR=str(tmp), GH_TOKEN="eval-offline", GH_REPO="example/fixture",
                   PATH=f"{FIXTURE / 'bin'}:{os.environ['PATH']}")
        if setup:
            setup(repo)
        output = errors = ""
        if not dry:
            skill_md = (ROOT / "skills" / skill / "SKILL.md").read_text()
            prompt = f"{OFFLINE}{task}\n\n<skill name=\"{skill}\">\n{skill_md}\n</skill>\n"
            agent = os.environ.get("EVAL_AGENT", DEFAULT_AGENT)
            r = subprocess.run(shlex.split(agent), cwd=repo, env=env, input=prompt,
                               capture_output=True, text=True, timeout=1800)
            output, errors = r.stdout, r.stderr
        gh_log = (tmp / "gh.log").read_text() if (tmp / "gh.log").exists() else ""
        # The agent may have left the repo on a branch; checks read whatever it left.
        return check(repo, gh_log, output), output + errors


def main():
    args = sys.argv[1:]
    dry = "--dry" in args
    names = [a for a in args if a != "--dry"] or list(CASES)
    unknown = [n for n in names if n not in CASES]
    if unknown:
        sys.exit(f"unknown case: {', '.join(unknown)} (have: {', '.join(CASES)})")
    bad = 0
    for name in names:
        results, output = run_case(name, dry)
        passed = all(ok for _, ok in results)
        if dry:
            # On the untouched fixture every case must fail, or its checks prove nothing.
            print(f"{'ok' if not passed else 'FAIL'}: {name} fails on the untouched fixture")
            bad += passed
            continue
        print(f"{'ok' if passed else 'FAIL'}: {name}")
        for label, ok in results:
            if not ok:
                print(f"  missed: {label}")
        if not passed:
            bad += 1
            print("  agent output (last 20 lines):")
            for line in output.strip().splitlines()[-20:]:
                print(f"    {line}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
