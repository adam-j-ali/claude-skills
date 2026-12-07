# hyperframes-promo: the site-forge video kit

Brief in, finished promo out, rendered by HyperFrames. The runbook (brief schema, formats menu,
pools, the rules this follows, and what the lint warnings mean) is
`~/.claude/skills/site-forge/references/hyperframes-video.md`.

```bash
python3 promo.py examples/example.brief.json build
python3 promo.py examples/example.brief.json render --format promo   # slow; background it
python3 promo.py examples/example.brief.json finish --format promo
```

| File | Job |
|---|---|
| `promo.py` | build (voice, captions, timing, music trim, HTML), render (lint + strict render), finish (loudness, poster, verify, sheet, ledger) |
| `measure_music.py` | beat grid and strong cues for a new track, in brag's cue schema |
| `audition.py` | labelled voice, music and SFX auditions from `~/money/video/pools` |
| `vendor/gsap.min.js` | GSAP 3.15.0 (free "no charge" licence), bundled so renders never fetch |
| `examples/` | worked briefs |

Media lives in `~/money/video/pools/` (licences in its `LICENSES.md`); films are written to
`~/money/video/hyperframes/<slug>/<format>/renders/`.
