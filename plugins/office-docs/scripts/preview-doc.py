#!/usr/bin/env python3
"""Render a .docx or .pdf so you can actually LOOK at it, with no LibreOffice.

Why this exists: on this machine `soffice` is a dead shim (points at an app that
is not installed) and poppler/pandoc are absent, so the document skills' stock
"convert to PDF and screenshot it" step fails. This uses what IS here:

    .docx  ->  /usr/bin/textutil (macOS's own Office Open XML reader)  ->  HTML
    .pdf   ->  PyMuPDF (fitz)                                         ->  PNG pages

Then serves the result over http on 127.0.0.1 (never 0.0.0.0) because
Claude-in-Chrome refuses file:// URLs.

Usage:
    preview-doc.py report.docx              # prints a URL to open
    preview-doc.py deck.pdf --dpi 140
    preview-doc.py report.docx --no-serve   # just write the render, don't serve
    preview-doc.py --stop                   # kill every server this script started

Port is auto-picked from a free one. Two concurrent sessions both hardcoding
8099 is a real failure mode: the loser serves nothing while the winner's site
answers on the URL you just handed over. Never hardcode.
"""
import argparse, http.server, os, pathlib, shutil, socket, socketserver, subprocess, sys, threading

STATE = pathlib.Path.home() / '.claude' / 'skills' / 'office-docs' / '.servers'


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def stop_all():
    if not STATE.exists():
        print('no servers recorded')
        return
    n = 0
    for line in STATE.read_text().split('\n'):
        line = line.strip()
        if not line:
            continue
        pid = int(line.split()[0])
        try:
            os.kill(pid, 15)
            print(f'  killed {line}')
            n += 1
        except ProcessLookupError:
            print(f'  already gone: {line}')
    STATE.unlink()
    print(f'{n} killed')


def render_docx(src, out):
    if not pathlib.Path('/usr/bin/textutil').exists():
        sys.exit('textutil missing - this script assumes macOS')
    dst = out / 'index.html'
    subprocess.run(['/usr/bin/textutil', '-convert', 'html', '-output', str(dst), str(src)],
                   check=True)
    # textutil emits no charset; without it Chrome guesses and mangles curly quotes.
    html = dst.read_text(errors='replace')
    if 'charset' not in html.lower():
        html = html.replace('<head>', '<head><meta charset="utf-8">', 1)
    dst.write_text(html)
    return dst


def render_pdf(src, out, dpi):
    try:
        import fitz
    except ImportError:
        sys.exit('PyMuPDF is missing: pip install PyMuPDF')
    doc = fitz.open(str(src))
    rows = []
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=dpi)
        name = f'page-{i:02d}.png'
        pix.save(str(out / name))
        rows.append(f'<figure><figcaption>page {i} &middot; {pix.width}x{pix.height}</figcaption>'
                    f'<img src="{name}" alt="page {i}"></figure>')
        print(f'  {name}  {pix.width}x{pix.height}')
    dst = out / 'index.html'
    dst.write_text(
        '<meta charset="utf-8"><title>%s</title>'
        '<style>body{margin:0;background:#f4f4f5;font:14px system-ui}'
        'figure{margin:0 0 24px}figcaption{padding:8px 12px;color:#26262a}'
        'img{display:block;max-width:100%%;height:auto;box-shadow:0 1px 4px rgba(0,0,0,.25)}'
        '</style>%s' % (src.name, ''.join(rows)))
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file', nargs='?')
    ap.add_argument('--port', type=int, default=None)
    ap.add_argument('--dpi', type=int, default=120)
    ap.add_argument('--no-serve', action='store_true')
    ap.add_argument('--stop', action='store_true')
    a = ap.parse_args()

    if a.stop:
        stop_all()
        return
    if not a.file:
        ap.error('file required (or --stop)')

    src = pathlib.Path(a.file).expanduser().resolve()
    if not src.exists():
        sys.exit(f'no such file: {src}')

    out = pathlib.Path('/private/tmp') / f'docpreview-{src.stem.replace(" ", "_")}'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)

    ext = src.suffix.lower()
    if ext in ('.docx', '.doc', '.dotx', '.rtf', '.odt'):
        render_docx(src, out)
    elif ext == '.pdf':
        render_pdf(src, out, a.dpi)
    else:
        sys.exit(f'unsupported: {ext}')

    print(f'rendered -> {out}/index.html')
    if a.no_serve:
        return

    port = a.port or free_port()

    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *ar, **kw):
            super().__init__(*ar, directory=str(out), **kw)

        def log_message(self, *ar):
            pass

    # 127.0.0.1 ONLY. Binding 0.0.0.0 publishes whatever is in this folder to the
    # whole Wi-Fi; an orphaned one of those was found still serving three days later.
    httpd = socketserver.TCPServer(('127.0.0.1', port), H)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    with STATE.open('a') as f:
        f.write(f'{os.getpid()} 127.0.0.1:{port} {src.name}\n')
    print(f'\n  http://127.0.0.1:{port}/index.html\n')
    print('Ctrl-C to stop, or: preview-doc.py --stop')
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        print('\nstopped')


if __name__ == '__main__':
    main()
