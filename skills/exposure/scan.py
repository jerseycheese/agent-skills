#!/usr/bin/env python3
"""Scan a git repo's whole history, plus exported issue text, for secrets and private details.

Never prints a matched value. Each one is shown as a short hash, its length and where it is.
"""
import argparse
import collections
import hashlib
import json
import re
import subprocess
import threading

RULES = {
    "private-key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY",
    "google-key": r"\bAIza[0-9A-Za-z_\-]{35}",
    "google-oauth": r"\bGOCSPX-[A-Za-z0-9_\-]{20,}|\bya29\.[A-Za-z0-9_\-]{20,}",
    "sk-key": r"\bsk-(?:ant-|proj-|or-)?[A-Za-z0-9_\-]{24,}",
    "stripe-key": r"\b[sr]k_live_[A-Za-z0-9]{16,}",
    "github-token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{50,})",
    "gitlab-npm-token": r"\bglpat-[A-Za-z0-9_\-]{20,}|\bnpm_[A-Za-z0-9]{36}",
    "aws-key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "slack": r"\bxox[baprs]-[A-Za-z0-9\-]{10,}|hooks\.slack\.com/services/T",
    "jwt": r"\beyJ[A-Za-z0-9_\-]{15,}\.eyJ[A-Za-z0-9_\-]{15,}\.",
    "url-password": r"\b[a-z][a-z0-9+]{2,12}://[^\s/:@\"'<>`${]{2,40}:[^\s/@\"'<>`${]{4,}@",
    "assigned-secret": r"(?i)(?:api[_-]?key|secret|token|passw(?:or)?d)[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-/+=]{20,}",
}
PRIVATE = {
    "email": r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.(?:com|net|org|me|io|gov|edu|co)\b",
    "phone": r"(?<![\w.\-/])\(?[2-9]\d{2}\)?[\-. ][2-9]\d{2}[\-. ]\d{4}(?![\w.\-])",
    "us-ssn": r"(?<![\w\-])\d{3}-\d{2}-\d{4}(?![\w\-])",
    "home-path": r"/(?:Users|home)/[A-Za-z][A-Za-z0-9._\-]+",
}
BINARY = re.compile(r"\.(png|jpe?g|gif|webp|woff2?|ttf|otf|ico|mp[34]|wav|ogg|webm|zip|gz|glb|pdf)$", re.I)
VENDORED = re.compile(r"(^|/)(node_modules|vendor)/")
EXAMPLE_EMAIL = re.compile(rb"@(?:example\.|users\.noreply\.|test\.)|noreply@", re.I)


def git(repo, *args, stdin=None):
    return subprocess.run(["git", "-C", repo, *args], input=stdin, capture_output=True, check=True).stdout


def latest_files(repo):
    """Map blob id to path for the files in the latest version."""
    rows = git(repo, "ls-tree", "-r", "-z", "HEAD").decode("utf8", "replace").split("\0")
    return {row.split()[2]: row.split("\t", 1)[1] for row in rows if "\t" in row}


def file_versions(repo, latest, include_vendored):
    """Yield (path, short id, bytes) once for every unique text file in history."""
    paths = {}
    found = list(latest.items())
    # Git names one path per blob, so the latest paths go first: they're the ones to act on.
    for line in git(repo, "rev-list", "--objects", "--all").decode("utf8", "replace").splitlines():
        sha, _, path = line.partition(" ")
        found.append((sha, path))
    for sha, path in found:
        if path and not BINARY.search(path) and (include_vendored or not VENDORED.search(path)):
            paths.setdefault(sha, path)
    if not paths:
        return
    info = git(repo, "cat-file", "--batch-check", stdin="\n".join(paths).encode() + b"\n").decode()
    rows = [row.split() for row in info.splitlines()]
    wanted = [r[0] for r in rows if len(r) == 3 and r[1] == "blob" and int(r[2]) < 3_000_000]
    proc = subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def feed():
        proc.stdin.write("".join(sha + "\n" for sha in wanted).encode())
        proc.stdin.close()

    threading.Thread(target=feed, daemon=True).start()
    while header := proc.stdout.readline():
        sha, _, size = header.decode().split()
        data = proc.stdout.read(int(size))
        proc.stdout.read(1)
        if b"\0" not in data[:2000]:
            yield paths[sha], sha[:8], data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True, help="mirror clone or .git folder")
    ap.add_argument("--text", action="append", default=[], help="JSON lines with u, t and b")
    ap.add_argument("--terms", help="private words, one per line")
    ap.add_argument("--secrets-only", action="store_true", help="skip emails, phones, paths and terms")
    ap.add_argument("--include-vendored", action="store_true", help="also scan node_modules and vendor")
    ap.add_argument("--out", help="write every location here as JSON")
    args = ap.parse_args()

    rules = dict(RULES) if args.secrets_only else {**RULES, **PRIVATE}
    if args.terms and not args.secrets_only:
        terms = [t.strip() for t in open(args.terms, encoding="utf8") if t.strip()]
        if terms:
            rules["private-term"] = r"(?i)(?<!\w)(?:" + "|".join(map(re.escape, terms)) + r")(?!\w)"
    compiled = {name: re.compile(rule.encode()) for name, rule in rules.items()}
    hits = collections.defaultdict(lambda: {"length": 0, "places": set()})

    def scan(data, place):
        for name, rule in compiled.items():
            for match in rule.finditer(data):
                value = match.group(0)
                if name == "email" and EXAMPLE_EMAIL.search(value):
                    continue
                hit = hits[name, hashlib.sha256(value.lower()).hexdigest()[:8]]
                hit["length"] = len(value)
                hit["places"].add(place)

    files = 0
    latest = latest_files(args.repo)
    for path, short, data in file_versions(args.repo, latest, args.include_vendored):
        files += 1
        scan(data, f"file:{path}@{short}")
    commits = 0
    for entry in git(args.repo, "log", "--all", "--format=%h%x00%ae%n%ce%n%B%x01").split(b"\x01"):
        sha, _, body = entry.strip().partition(b"\0")
        if sha:
            commits += 1
            scan(body, f"commit:{sha.decode()}")
    posts = 0
    for name in args.text:
        for line in open(name, encoding="utf8"):
            if line.strip():
                post = json.loads(line)
                posts += 1
                scan(f"{post.get('t') or ''}\n{post.get('b') or ''}".encode(), f"post:{post['u']}")

    head = {sha[:8] for sha in latest}
    print(f"searched {files} file versions, {commits} commits, {posts} posts")
    report = []
    order = list(rules)
    for (name, digest), hit in sorted(hits.items(), key=lambda kv: (order.index(kv[0][0]), -len(kv[1]["places"]))):
        places = sorted(hit["places"])
        current = any(p.startswith("file:") and p.rsplit("@", 1)[-1] in head for p in places)
        report.append({"type": name, "id": digest, "length": hit["length"], "in_latest": current, "places": places})
        shown = ", ".join(places[:3]) + (f", +{len(places) - 3} more" if len(places) > 3 else "")
        print(f"{name:17} {digest} len={hit['length']:<4} {'latest ' if current else 'history'} {shown}")
    if args.out:
        with open(args.out, "w", encoding="utf8") as out:
            json.dump(report, out, indent=1)


if __name__ == "__main__":
    main()
