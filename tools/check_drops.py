#!/usr/bin/env python3
"""Compare a freshly built STinGer database with the published one before the nightly publish.

    check_drops.py <published full.json.zip> <new full.json.zip> <report.md>

Writes a short Markdown report of games added to and removed from the menu (by name, top-level
folders only, not the By Hardware / By Year copies). Exit codes:
    0  something changed and nothing left Core STGs: safe to publish
    1  nothing changed (ignoring the timestamp): skip publishing
    2  a Core STGs folder lost games (more removed than added): hold the publish for a person
A one-for-one swap (an MRA renamed, Rapid Hero -> Arcadia) doesn't hold it. A net loss usually
means an upstream rename the build's rules don't know yet, as with kuze's NMK16 cores in
December 2026, or a game really leaving upstream (rerun the workflow with force to publish).
"""
import json
import sys
import zipfile


def load(path):
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read(z.namelist()[0]))


def menu(db):
    """{folder: {game names}} for the top-level STinGer folders."""
    out = {}
    for path in db["files"]:
        if not path.endswith(".mra"):
            continue
        parts = path.split("/")
        if "_By Hardware" in parts or "_By Year" in parts:
            continue
        folder = "/".join(parts[1:-1]) or "_Arcade"
        out.setdefault(folder, set()).add(parts[-1][:-4])
    return out


def main(old_path, new_path, report_path):
    old, new = load(old_path), load(new_path)
    if old["files"] == new["files"]:
        open(report_path, "w").write("No changes.\n")
        return 1
    a, b = menu(old), menu(new)
    lines, core_drops = [], 0
    for folder in sorted(set(a) | set(b)):
        gone = sorted(a.get(folder, set()) - b.get(folder, set()))
        came = sorted(b.get(folder, set()) - a.get(folder, set()))
        if not gone and not came:
            continue
        lines.append(f"### {folder}")
        lines += [f"- removed: {g}" for g in gone] + [f"- added: {g}" for g in came]
        lines.append("")
        if folder.startswith("_Core STGs"):
            core_drops += max(0, len(gone) - len(came))
    other = len(set(new["files"]) ^ set(old["files"])) or sum(
        old["files"][k] != new["files"][k] for k in old["files"] if k in new["files"])
    head = (f"**Core STGs lost {core_drops} game(s).** Not published. If an upstream core or MRA was "
            "renamed, fix the build's rules; if the games really left upstream, rerun the workflow with "
            "force.\n\n" if core_drops else "")
    body = "\n".join(lines) if lines else f"No menu changes ({other} file changes: cores, ROMs or hashes).\n"
    open(report_path, "w").write(head + body)
    return 2 if core_drops else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
