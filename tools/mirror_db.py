"""Mirror the MRAs a Downloader database points at into a local folder the pipeline can read.

usage: python3 -I tools/mirror_db.py <db.json or db.json.zip> <out_dir>

For databases (like shmupfan's) whose MRAs live in other repos, each MRA's raw.githubusercontent
URL is fetched through git (one batched download per repo) and written to <out_dir>/<db path>. Also writes:
  <out_dir>/.urls.json  - db path -> original URL, so build_db.py links to the real source
  <out_dir>/.rbf_list   - core names the database ships, for core_check.py
"""
import json, os, re, subprocess, sys, urllib.parse, zipfile

def load(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        return json.load(z.open(z.namelist()[0]))
    return json.load(open(path, encoding="utf-8"))

def main(db_path, out):
    db = load(db_path)
    base = db.get("base_files_url", "")
    cache = os.path.join(out, ".repos")
    os.makedirs(cache, exist_ok=True)
    urls, rbfs, wanted = {}, [], {}   # wanted: (rdir, ref) -> [(db path, repo path, url)]
    for p, f in db["files"].items():
        if p.lower().endswith(".rbf"):
            rbfs.append(os.path.basename(p)[:-4])
        if not p.lower().endswith(".mra"):
            continue
        url = f.get("url") or base + urllib.parse.quote(p)
        m = re.match(r"https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)", url)
        if not m:
            print("skip (not a GitHub raw URL):", p); continue
        owner, repo, ref, rpath = m.group(1), m.group(2), m.group(3), urllib.parse.unquote(m.group(4))
        rdir = os.path.join(cache, f"{owner}__{repo}")
        if not os.path.isdir(rdir):
            subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout",
                            f"https://github.com/{owner}/{repo}", rdir], check=True)
        wanted.setdefault((rdir, ref), []).append((p, rpath, url))
    # one batched download per repo and ref, instead of one request per file (which took the
    # nightly run past an hour)
    for (rdir, ref), items in wanted.items():
        if subprocess.run(["git", "-C", rdir, "rev-parse", "-q", "--verify", ref + "^{commit}"],
                          capture_output=True).returncode:
            subprocess.run(["git", "-C", rdir, "fetch", "-q", "origin", ref], check=False)
        listed = set(subprocess.run(["git", "-C", rdir, "-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", ref],
                                    capture_output=True, text=True).stdout.splitlines())
        paths = sorted({r for _, r, _ in items if r in listed})
        # download all the needed blobs in one request; a partial clone's checkout would
        # otherwise fetch them one request per file
        tree = subprocess.run(["git", "-C", rdir, "-c", "core.quotePath=false", "ls-tree", "-r", ref], capture_output=True,
                              text=True).stdout.splitlines()
        want = set(paths)
        oids = [l.split("\t", 1)[0].split()[2] for l in tree if l.split("\t", 1)[-1] in want]
        if oids:
            subprocess.run(["git", "-C", rdir, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q",
                            "origin", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no",
                            "--filter=blob:none", "--stdin"], input="\n".join(oids).encode(), check=False)
        blobs = {}
        oid_of = {l.split("\t", 1)[-1]: l.split("\t", 1)[0].split()[2] for l in tree}
        cat = subprocess.run(["git", "-C", rdir, "cat-file", "--batch"], capture_output=True,
                             input="\n".join(oid_of[r] for r in paths).encode() + b"\n").stdout
        pos = 0
        for r in paths:  # parse "<oid> blob <size>\n<data>\n" records in order
            nl = cat.index(b"\n", pos)
            head = cat[pos:nl].split()
            if len(head) == 3 and head[1] == b"blob":
                size = int(head[2]); blobs[r] = cat[nl + 1:nl + 1 + size]; pos = nl + 1 + size + 1
            else:
                pos = nl + 1
        for p, rpath, url in items:
            if rpath not in blobs:
                print("skip (not found upstream):", p); continue
            dest = os.path.join(out, p)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as b:
                b.write(blobs[rpath])
            urls[p] = url
    json.dump(urls, open(os.path.join(out, ".urls.json"), "w"), indent=1)
    open(os.path.join(out, ".rbf_list"), "w").write("\n".join(rbfs) + "\n")
    print(f"mirrored {len(urls)} MRAs, {len(rbfs)} cores listed")

if __name__ == "__main__":
    main(*sys.argv[1:])
