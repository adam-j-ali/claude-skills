#!/usr/bin/env python3
"""Build an explicit publish directory, and refuse to ship build artefacts.

Deploying a project root once published a client's HOME ADDRESS (research/BRIEF.md) and a
tracker PASSWORD (tracker.py). `.netlifyignore` does NOT stop this: it is not honoured by
`netlify deploy --dir`. The only reliable fix is to publish a directory that never contained
those files in the first place.

    python3 make-dist.py <project-dir>        # writes <project-dir>/dist
    netlify deploy --prod --dir dist
"""
import pathlib, shutil, sys

KEEP_EXT = {'.html','.css','.js','.mjs','.xml','.txt','.toml','.webp','.jpg','.jpeg','.png',
            '.svg','.gif','.ico','.mp4','.webm','.woff','.woff2','.ttf','.pdf','.vtt','.mp3','.avif'}
KEEP_NAME = {'_headers','_redirects','netlify.toml','robots.txt','sitemap.xml','favicon.ico',
             'site.webmanifest','manifest.json'}
SKIP_DIR = {'node_modules','.git','.netlify','__pycache__','dist','research','ledger',
            '.impeccable','out','src','.vscode','notes','scratch',
            # The whole build directory, not just the .py in it. BLOCK_SUFFIX
            # caught build/*.py while build/ogcard.js sailed straight through
            # into dist. A generator's helper JS is as much an artefact as the
            # generator. Caught on junkremoval-demo 2026-08-05.
            'build','_tools','tools','generator',
            # QA/review artefacts are images, so KEEP_EXT would publish them.
            # Caught on lawncare-demo 2026-08-01: a 7,746px full-page
            # screenshot shipped into dist and the script reported "0 withheld".
            'qa','screenshots','shots','tmp','.tmp','originals','raw','source',
            # The Remotion project. Only the RENDERED mp4 ships, and it ships by
            # being copied into assets/video first. Left in, this published 13
            # duplicate stills, the music bed, the raw VO mp3 and the VO SCRIPT,
            # for 15MB of dead weight on the public site. Caught on the concrete-scanning client
            # 2026-08-11 by the LAN-preview guard, not by this script.
            'remotion','promo-src'}

# Names that are a build directory at the TOP LEVEL but a legitimate asset
# folder deeper down. Matching these at any depth dropped assets/video/promo.mp4,
# which is the one file the whole Remotion project exists to produce.
SKIP_TOP_ONLY = {'video', 'assets/source'}
BLOCK_NAME = {'package.json','package-lock.json','tsconfig.json','yarn.lock','.env',
              # social-card SOURCE and its helper: they render the card, they
              # are not the card. Naming only the .html let the .js through.
              'ogcard.html','ogcard.js','og.html','card.html',
                # The authored full stylesheet, when a build splits CSS into a
                # critical inline block plus a deferred file. source.css is a
                # build INPUT: no page links it, so publishing it is ~49KB of
                # dead weight and a second copy of the same rules.
                # Caught on junkremoval-demo 2026-08-05.
                'source.css','source.less','source.scss'}
BLOCK_SUFFIX = ('.py','.md','.sh','.log','.srt','.bak','.frag','.ts','.tsx','.map')


def build(root: pathlib.Path):
    dist = root / 'dist'
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir()
    kept, blocked, skipped_dirs = [], [], set()
    for p in root.rglob('*'):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        hit = next((part for part in rel.parts if part in SKIP_DIR), None)
        if not hit and rel.parts and rel.parts[0] in SKIP_TOP_ONLY:
            hit = rel.parts[0]
        if hit:
            # count it. Reporting "0 withheld" while silently dropping a whole
            # directory is the signal that let a qa/ folder ship unnoticed.
            skipped_dirs.add(hit)
            blocked.append(str(rel))
            continue
        if p.name in BLOCK_NAME or p.name.endswith(BLOCK_SUFFIX) or '.bak' in p.name:
            blocked.append(str(rel)); continue
        if p.suffix.lower() in KEEP_EXT or p.name in KEEP_NAME:
            t = dist / rel
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, t)
            kept.append(str(rel))
        else:
            blocked.append(str(rel))
    fn = root / 'netlify'                      # serverless functions must ship
    if fn.exists():
        shutil.copytree(fn, dist / 'netlify', dirs_exist_ok=True)
    return kept, blocked, sorted(skipped_dirs)


if __name__ == '__main__':
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').expanduser().resolve()
    kept, blocked, skipped_dirs = build(root)
    if not (root / 'dist' / 'index.html').exists():
        sys.exit("ABORT: dist has no index.html. Check the project layout before deploying.")
    print(f"dist ready: {len(kept)} files published, {len(blocked)} withheld")
    if skipped_dirs:
        print("withheld (whole directories):", ", ".join(skipped_dirs + ['']).strip(', '))
    notable = [b for b in blocked
               if b.endswith(('.py', '.md', '.sh', '.log')) or 'package' in b
               or 'ogcard' in b][:10]
    if notable:
        print("withheld (build artefacts):", ", ".join(notable))
