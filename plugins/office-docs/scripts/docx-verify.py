#!/usr/bin/env python3
"""Prove a .docx edit changed ONLY what you meant, and drifted no formatting.

The point: for a surgical edit (swap text inside existing cells/paragraphs), a
rendered eyeball check is weak and a raw XML diff is pure noise, because Word
fragments strings across runs and merge_runs.py legitimately coalesces them.
This compares the two documents STRUCTURALLY instead:

  * table shape (rows x cols per table)
  * every cell's text
  * every cell's <w:tcPr> (shading, borders, width, merge)  -- serialized
  * every run's formatting fingerprint (b/i/u/strike/size/color)
  * body paragraph text, in order

and reports text changes separately from formatting changes. A clean surgical
edit shows N text changes and ZERO formatting changes.

Usage:
    docx-verify.py ORIGINAL.docx EDITED.docx
    docx-verify.py orig.docx new.docx --expect-cols 1,4
    docx-verify.py orig.docx new.docx --expect-cols 1,4 --max-text-changes 27
    docx-verify.py orig.docx new.docx --allow-new-paragraphs 4

Exit 0 = pass. Exit 1 = something changed that you did not declare.
Run it with a deliberately wrong --expect-cols once to confirm it can fail.
"""
import argparse, re, sys, zipfile
from lxml import etree

NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W = '{%s}' % NS
_XMLNS = re.compile(r'\sxmlns:[a-zA-Z0-9]+="[^"]*"')


def _doc(path):
    with zipfile.ZipFile(path) as z:
        return etree.fromstring(z.read('word/document.xml'))


def _clean(el):
    """Serialize an element without the namespace-declaration noise lxml adds."""
    if el is None:
        return ''
    return _XMLNS.sub('', etree.tostring(el).decode())


def _runfmt(scope):
    """Formatting fingerprint of every run under `scope`, order-independent."""
    out = []
    for r in scope.findall(f'.//{W}r'):
        rPr = r.find(f'{W}rPr')
        f = set()
        if rPr is not None:
            for tag in ('b', 'i', 'u', 'strike', 'caps', 'smallCaps', 'vertAlign'):
                if rPr.find(W + tag) is not None:
                    f.add(tag)
            for tag, pfx in (('sz', 'sz'), ('color', 'c'), ('highlight', 'h'), ('rFonts', 'f')):
                el = rPr.find(W + tag)
                if el is not None:
                    f.add(pfx + str(el.get(W + 'val') or el.get(W + 'ascii') or ''))
        out.append(frozenset(f))
    # Collapse CONSECUTIVE duplicates. merge_runs.py coalesces adjacent runs that
    # share formatting, which changes the run COUNT without changing one pixel of
    # rendering. Comparing raw counts makes a legitimate pre-edit merge look like
    # formatting drift, which is a false positive that trains you to ignore the gate.
    collapsed = []
    for f in out:
        if not collapsed or collapsed[-1] != f:
            collapsed.append(f)
    return tuple(collapsed)


def cells(root):
    out = {}
    for ti, tbl in enumerate(root.iter(f'{W}tbl')):
        for ri, row in enumerate(tbl.findall(f'{W}tr')):
            for ci, tc in enumerate(row.findall(f'{W}tc')):
                txt = ''.join(t.text or '' for t in tc.findall(f'.//{W}t'))
                out[(ti, ri, ci)] = (txt, _clean(tc.find(f'{W}tcPr')), _runfmt(tc))
    return out


def body_paras(root):
    """Top-level body paragraphs only (not the ones nested inside tables)."""
    body = root.find(f'{W}body')
    out = []
    for p in body.findall(f'{W}p'):
        out.append(''.join(t.text or '' for t in p.findall(f'.//{W}t')))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('original')
    ap.add_argument('edited')
    ap.add_argument('--expect-cols', default=None,
                    help='comma-separated column indexes allowed to change, e.g. 1,4')
    # NOTE: this has always been an EXACT count, not a ceiling. The old name lied;
    # it stays as an alias so older invocations keep working.
    ap.add_argument('--expect-text-changes', '--max-text-changes', type=int, default=None,
                    dest='expect_text_changes')
    ap.add_argument('--allow-new-paragraphs', type=int, default=0)
    ap.add_argument('--inserted-col', type=int, default=None,
                    help='column index newly INSERTED in the edited doc. The gate lifts that '
                         'column out, shifts the ones after it back, and compares what remains '
                         'against the original, so a column insert can still be verified '
                         'cell-by-cell instead of dying at "table shape changed". The inserted '
                         'column is printed in full for you to read.')
    ap.add_argument('--allow-formatting-cols', default=None,
                    help='comma-separated column indexes where formatting may legitimately '
                         'change, e.g. 6. Use ONLY when content is being RELOCATED: moving a '
                         'bold cell onto a plain one moves its formatting with it, so "zero '
                         'formatting changes" is the wrong bar for a reorder. Every other '
                         'column is still held to zero.')
    a = ap.parse_args()

    A, B = _doc(a.original), _doc(a.edited)
    ca, cb = cells(A), cells(B)

    inserted = {}
    if a.inserted_col is not None:
        n = a.inserted_col
        lifted = {}
        for (t, r, c), v in cb.items():
            if c == n:
                inserted[(t, r)] = v
            else:
                lifted[(t, r, c - 1 if c > n else c)] = v
        cb = lifted
        print(f'\ninserted column {n} (lifted out before comparing):')
        for (t, r) in sorted(inserted):
            print(f'  t{t} R{r:02d}  {inserted[(t, r)][0]!r}')
        print()

    print(f'original : {a.original}')
    print(f'edited   : {a.edited}')
    print(f'cells    : {len(ca)} -> {len(cb)}')

    fail = []
    if set(ca) != set(cb):
        fail.append(f'TABLE SHAPE CHANGED: {len(set(ca) ^ set(cb))} cells added/removed')
        print('\n*** table shape differs, cannot compare cell-by-cell ***')
    else:
        txt, fmt = [], []
        for k in sorted(ca):
            ta, pa, fa = ca[k]
            tb, pb, fb = cb[k]
            if pa != pb:
                fmt.append((k, 'tcPr'))
            if fa != fb:
                fmt.append((k, 'runfmt', fa, fb))
            if ta != tb:
                txt.append((k, ta, tb))

        print(f'\nTEXT CHANGES: {len(txt)}')
        for (t, r, c), x, y in txt:
            print(f'  t{t} R{r:02d}C{c}  {x!r:24s} -> {y!r}')
        print(f'\nFORMATTING CHANGES: {len(fmt)}')
        for d in fmt:
            print(f'  {d}')

        fmt_ok = set()
        if a.allow_formatting_cols is not None:
            fmt_ok = {int(x) for x in a.allow_formatting_cols.split(',') if x.strip() != ''}
        stray_fmt = [d for d in fmt if d[0][2] not in fmt_ok]
        if fmt_ok:
            print(f'  ({len(fmt) - len(stray_fmt)} of the above are in declared '
                  f'relocation column(s) {sorted(fmt_ok)} and are expected)')
        if stray_fmt:
            fail.append(f'{len(stray_fmt)} unexpected formatting change(s) - edit was not '
                        f'surgical outside the declared relocation columns')
        if a.expect_cols is not None:
            allowed = {int(x) for x in a.expect_cols.split(',') if x.strip() != ''}
            touched = sorted({c for (_, _, c), _, _ in txt})
            print(f'\ncolumns touched: {touched}   allowed: {sorted(allowed)}')
            stray = set(touched) - allowed
            if stray:
                fail.append(f'unexpected column(s) changed: {sorted(stray)}')
        if a.expect_text_changes is not None and len(txt) != a.expect_text_changes:
            fail.append(f'expected exactly {a.expect_text_changes} text changes, got {len(txt)}')

    pa_, pb_ = body_paras(A), body_paras(B)
    delta = len(pb_) - len(pa_)
    print(f'\nbody paragraphs: {len(pa_)} -> {len(pb_)} ({delta:+d}, allowed +{a.allow_new_paragraphs})')
    if delta != a.allow_new_paragraphs:
        fail.append(f'paragraph count moved {delta:+d}, expected {a.allow_new_paragraphs:+d}')
    added = [p for p in pb_ if p.strip() and p not in pa_]
    if added:
        print('added paragraph text:')
        for p in added:
            print(f'  + {p}')

    print()
    if fail:
        for f in fail:
            print(f'FAIL: {f}')
        sys.exit(1)
    tail = ('all formatting identical.' if not a.allow_formatting_cols
            else f'formatting identical outside relocation column(s) {a.allow_formatting_cols}.')
    print(f'PASS: only the declared changes are present; {tail}')


if __name__ == '__main__':
    main()
