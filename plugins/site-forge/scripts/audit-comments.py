#!/usr/bin/env python3
"""Flags internal working material shipped inside a published site's comments.

Written after a paying client's live site was found serving, in its public
HTML/CSS/JS comments: the client's name and what he asked for, the operator's
own name plus a verbatim quote of his feedback, his exact phone model, and the
project name of a DIFFERENT client. All of it invisible in the rendered page
and one View Source away.

A comment is not private just because nobody reads comments. Ship the
engineering rationale; never ship who said it.

    python3 audit-comments.py <site-dir> [...]      # a dir, or its dist/
    python3 audit-comments.py --fleet ~/money       # every site at once
non-zero exit = something private is in the published output.
"""
import os, re, sys

# People, clients and sibling projects that must never appear in public output.
# Your own name, your clients' and their staff's names, and your project slugs
# go one per line in the file AUDIT_COMMENTS_NAMES names (default
# ~/.config/site-forge/private-names.txt), so the roster never ships with the tool.
_NAMES_FILE = os.path.expanduser(os.environ.get(
    'AUDIT_COMMENTS_NAMES', '~/.config/site-forge/private-names.txt'))
_NAMES = ([re.escape(l.strip()) for l in open(_NAMES_FILE, encoding='utf-8')
           if l.strip() and not l.startswith('#')]
          if os.path.isfile(_NAMES_FILE) else [])
FLAG = re.compile(r'\b(' + ''.join(n + '|' for n in _NAMES) +
    r'client asked|he asked|she asked|they asked|per the client'
    r'|demo site|unofficial|not affiliated'
    r'|todo|fixme|xxx\b|hack\b'
    r'|prompt|claude|chatgpt|copilot'
    r')\b', re.I)

def comments(path):
    ext = os.path.splitext(path)[1].lower()
    if ext not in ('.html', '.css', '.js', '.svg'):
        return []
    try:
        t = open(path, encoding='utf-8', errors='ignore').read()
    except OSError:
        return []
    if ext in ('.html', '.svg'):
        out = re.findall(r'<!--(.*?)-->', t, re.S)
    elif ext == '.css':
        out = re.findall(r'/\*(.*?)\*/', t, re.S)
    else:
        # Block comments, plus whole-line // only: an inline // would match
        # the slashes inside a URL or a regex literal.
        out = re.findall(r'/\*(.*?)\*/', t, re.S)
        out += [m.group(1) for m in re.finditer(r'(?m)^\s*//(.*)$', t)]
    return [re.sub(r'\s+', ' ', c).strip() for c in out if c.strip()]

# Third-party code we vendored. Its TODOs belong to its authors, and flagging
# them buries the handful of comments that are actually ours.
VENDOR = re.compile(r'(/vendor/|/lib/|/three/|/gsap|/lenis|\.min\.|\.bundle\.)', re.I)

def audit(site):
    root = os.path.join(site, 'dist')
    if not os.path.isdir(root):
        root = site
    # A site is not leaking by naming itself. Your name heading your own site's
    # stylesheet is branding; a client's name heading that client's site is theirs.
    # Match on a shared prefix so a name and its site folder (smith ~ smith-plumbing)
    # exempt each other, while the same name on another client's site stays a finding.
    parts = [x.lower() for x in re.split(r'[-_]', os.path.basename(site.rstrip('/'))) if len(x) >= 4]
    def is_own(tok):
        tok = tok.lower()
        return len(tok) >= 4 and any(p.startswith(tok) or tok.startswith(p) for p in parts)
    total, bad = 0, []
    for d, _, fs in os.walk(root):
        if any(p in d for p in ('/research', '/src', '/build', '/node_modules', '/.git')):
            continue
        for f in fs:
            p = os.path.join(d, f)
            if VENDOR.search(p):
                continue
            for c in comments(p):
                total += 1
                m = FLAG.search(c)
                if m and not is_own(m.group(0)):
                    bad.append((os.path.relpath(p, root), m.group(0), c))
    return total, bad

def main(argv):
    if argv and argv[0] == '--fleet':
        base = os.path.expanduser(argv[1] if len(argv) > 1 else '~/money')
        sites = sorted(os.path.join(base, d) for d in os.listdir(base)
                       if os.path.isdir(os.path.join(base, d))
                       and not d.startswith(('.', '_'))
                       and (os.path.exists(os.path.join(base, d, 'index.html'))
                            or os.path.isdir(os.path.join(base, d, 'dist'))))
    else:
        sites = [os.path.expanduser(a) for a in argv] or ['.']
    dirty = 0
    for s in sites:
        total, bad = audit(s)
        name = os.path.basename(s.rstrip('/')) or s
        if bad:
            dirty += 1
            print(f'\n*** {name}: {len(bad)} of {total} comments leak internal material')
            for path, tok, c in bad:
                print(f'    [{path}] matched {tok!r}')
                print(f'      {c[:200]}{"…" if len(c) > 200 else ""}')
        else:
            print(f'    {name}: {total} comments, clean')
    print(f'\n{dirty} site(s) leaking' if dirty else '\nall clean')
    return 1 if dirty else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
