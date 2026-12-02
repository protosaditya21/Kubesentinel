#!/usr/bin/env python3
"""Accumulate GitHub clone traffic into a CSV (GitHub keeps only 14 days).

Usage:
    python collect_clones.py OWNER REPO [output.csv]
Run it at least every 14 days (daily is best).
"""
import csv
import json
import os
import subprocess
import sys


def fetch(owner, repo):
    cmd = [
        "gh", "api",
        "-H", "Accept: application/vnd.github+json",
        "-H", "X-GitHub-Api-Version: 2026-03-10",
        f"/repos/{owner}/{repo}/traffic/clones",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"gh api failed: {r.stderr.strip()}")
    return json.loads(r.stdout)["clones"]


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, newline="") as f:
        return {row["date"]: row for row in csv.DictReader(f)}


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit("Usage: python collect_clones.py OWNER REPO [output.csv]")
    owner, repo = sys.argv[1], sys.argv[2]
    path = sys.argv[3] if len(sys.argv) == 4 else "clones_history.csv"

    rows = load(path)
    for c in fetch(owner, repo):
        date = c["timestamp"][:10]  # YYYY-MM-DD
        rows[date] = {"date": date, "clones": c["count"], "unique_cloners": c["uniques"]}

    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "clones", "unique_cloners"])
        w.writeheader()
        for date in sorted(rows):
            w.writerow(rows[date])

    total = sum(int(r["clones"]) for r in rows.values())
    print(f"{len(rows)} days saved to {path} | total clones: {total}")


if __name__ == "__main__":
    main()