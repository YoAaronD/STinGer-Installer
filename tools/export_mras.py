#!/usr/bin/env python3
"""Write a repo's _Arcade MRA files into its folder straight from git, in two requests.

    export_mras.py <repo dir> [ref]

For the blobless clones fetch_sources.sh makes: lists the MRA files under _Arcade at <ref>
(default HEAD), downloads all their blobs in one fetch, then writes them out with
`git cat-file --batch`. A checkout would instead fetch blobs one request per file (and, with an
empty index, every file in the repo), which never finished on a fresh GitHub Actions runner.
"""
import os
import subprocess
import sys


def main(repo, ref="HEAD"):
    tree = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "-z", ref],
                          capture_output=True, check=True).stdout.split(b"\0")
    files = []  # (oid, path)
    for entry in filter(None, tree):
        meta, path = entry.split(b"\t", 1)
        path = path.decode("utf-8", "surrogateescape")
        if path.startswith("_Arcade/") and path.lower().endswith(".mra"):
            files.append((meta.split()[2].decode(), path))
    oids = "\n".join(o for o, _ in files).encode()
    subprocess.run(["git", "-C", repo, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "origin",
                    "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no",
                    "--filter=blob:none", "--stdin"], input=oids, check=True)
    out = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input=oids + b"\n",
                         capture_output=True, check=True).stdout
    pos = 0
    for oid, path in files:  # "<oid> blob <size>\n<data>\n" per file, in order
        nl = out.index(b"\n", pos)
        header = out[pos:nl].split()
        if len(header) < 3 or header[1] != b"blob":
            print("skip (missing):", path)
            pos = nl + 1
            continue
        size = int(header[2])
        data = out[nl + 1:nl + 1 + size]
        pos = nl + 1 + size + 1
        dest = os.path.join(repo, path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
    print(f"{repo}: {len(files)} MRAs")


if __name__ == "__main__":
    main(*sys.argv[1:3])
