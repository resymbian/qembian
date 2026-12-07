#!/usr/bin/env python3
"""Rewrite a patch so its hunk lines use the line endings of the target files.

Some Symbian sources are CRLF while the patches that touch them were written
with LF (or the other way round), and GNU patch refuses such a hunk with
"different line endings". This writes a normalized copy of the patch to stdout;
apply it with `patch --binary` so the copied bytes are not touched again.

    tools/patch_eol.py PATCH > normalized.patch
"""
import os
import sys


def target_ending(pkg, path):
    """CRLF if the file the patch edits ends its lines that way, else LF."""
    full = os.path.join(pkg, path)
    try:
        with open(full, 'rb') as f:
            data = f.read(200000)
    except OSError:
        return b'\n'
    if not data:
        return b'\n'
    crlf = data.count(b'\r\n')
    return b'\r\n' if crlf > data.count(b'\n') - crlf else b'\n'


def normalize(pkg, raw):
    out = []
    ending = b'\n'
    in_hunk = False
    for line in raw:
        if line.startswith(b'--- ') or line.startswith(b'diff '):
            in_hunk = False
        if line.startswith(b'--- '):
            ending = None                      # decided at +++ (its b/ path)
        elif line.startswith(b'+++ ') and ending is None:
            path = line[4:].split(b'\t')[0].strip()
            if path.startswith(b'b/'):
                path = path[2:]
            ending = target_ending(pkg, path.decode('utf-8', 'replace'))
        elif line.startswith(b'@@'):
            in_hunk = True

        if in_hunk and ending and line[:1] in (b' ', b'-', b'+'):
            out.append(line.rstrip(b'\r') + ending)
        else:
            out.append(line.rstrip(b'\r'))
    return out


def main():
    # Runs inside the squeeze build container too, where python is 2.6.
    pkg = os.environ.get('PATCH_PKG', '.')
    inp = getattr(sys.stdin, 'buffer', sys.stdin)
    out = getattr(sys.stdout, 'buffer', sys.stdout)
    raw = inp.read().split(b'\n')
    out.write(b'\n'.join(normalize(pkg, raw)))


if __name__ == '__main__':
    main()
