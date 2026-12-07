#!/usr/bin/env python3
"""Parallel HTTP range downloader for the largest pinned source archive.

Use only to speed up scripts/fetch.sh; fetch.sh still verifies sha256.
"""
import concurrent.futures
import hashlib
import os
import subprocess
import sys
import urllib.request

URL = "https://archive.org/download/nokia_sdks_n_dev_tools/PDK_4_0a.zip"
DEST = "downloads/PDK_4_0a.zip"
SHA = "1ca8e880d36288bd3c478042e62f7b2b7b1d368910dbd2b654d1cd6a5b93b08e"
PARTS = 16


def size():
    req = urllib.request.Request(URL, method="HEAD")
    with urllib.request.urlopen(req) as r:
        return int(r.headers["Content-Length"])


def fetch_part(i, start, end, total):
    out = DEST + ".part%d" % i
    if os.path.exists(out) and os.path.getsize(out) == end - start + 1:
        return out
    req = urllib.request.Request(URL, headers={"Range": "bytes=%d-%d" % (start, end)})
    with urllib.request.urlopen(req) as r, open(out, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    return out


def main():
    total = size()
    step = (total + PARTS - 1) // PARTS
    ranges = [(i, i * step, min(total - 1, (i + 1) * step - 1)) for i in range(PARTS)]
    ranges = [(i, s, e) for i, s, e in ranges if s <= e]
    print("total=%d parts=%d" % (total, len(ranges)), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=PARTS) as ex:
        futures = [ex.submit(fetch_part, i, s, e, total) for i, s, e in ranges]
        for fut in concurrent.futures.as_completed(futures):
            print("done %s" % fut.result(), flush=True)
    with open(DEST, "wb") as out:
        for i, _, _ in ranges:
            with open(DEST + ".part%d" % i, "rb") as part:
                while True:
                    chunk = part.read(1 << 20)
                    if not chunk:
                        break
                    out.write(chunk)
    h = hashlib.sha256()
    with open(DEST, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    got = h.hexdigest()
    print("sha256 %s" % got, flush=True)
    if got != SHA:
        print("CHECKSUM MISMATCH", file=sys.stderr)
        return 1
    for i, _, _ in ranges:
        os.unlink(DEST + ".part%d" % i)
    return 0


if __name__ == "__main__":
    sys.exit(main())
