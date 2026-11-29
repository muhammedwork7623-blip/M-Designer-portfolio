# -*- coding: utf-8 -*-
"""Render the résumé to a one-page A4 PDF.

The PDF is not a separate document: it is the print view of the live site, so the
data can never drift from what a visitor reads online. This step boots a local
server, opens the chosen page in Chromium, applies the print stylesheet and writes
assets/cv/muhammad-almasri-cv.pdf.

Run after build_data.py. Requires: playwright (pip install playwright).
    python cv_pdf.py            # from site/build/
"""
import os
import socket
import subprocess
import sys
import time
from contextlib import closing

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "cv", "muhammad-almasri-cv.pdf")
PAGE = "v2.html"


def free_port():
    with closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    port = free_port()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                           cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            try:
                br = pw.chromium.launch(channel="chrome", headless=True)
            except Exception:
                br = pw.chromium.launch(headless=True)
            p = br.new_page(viewport={"width": 1280, "height": 900})
            p.goto(f"http://127.0.0.1:{port}/{PAGE}", wait_until="load")
            p.evaluate("localStorage.setItem('mdv2-lang','ar')")
            p.reload(wait_until="load")
            p.wait_for_timeout(3500)
            p.emulate_media(media="print")
            p.wait_for_timeout(600)
            p.pdf(path=OUT, format="A4", print_background=True,
                  margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
                  scale=0.86)
            br.close()
    finally:
        srv.terminate()
    pages = 1
    try:
        data = open(OUT, "rb").read()
        pages = max(1, data.count(b"/Type /Page") - data.count(b"/Type /Pages"))
    except Exception:
        pass
    print(f"cv pdf: {os.path.getsize(OUT) / 1024:.0f} KB, ~{pages} page(s) -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
