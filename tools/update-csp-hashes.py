#!/usr/bin/env python3
"""Recompute the Content-Security-Policy hashes in index.html.

The page's CSP allows only the exact inline <script> and <style> blocks it ships
with, identified by their SHA-256 hashes. Any edit to a script or style block
changes its hash, so run this after every change, then commit index.html:

    python tools/update-csp-hashes.py index.html

Run with --check to verify without writing (exit code 1 if out of date).
Standard library only.
"""
import base64
import hashlib
import re
import sys

CSP_TEMPLATE = (
    "default-src 'none'; script-src {scripts}; style-src {styles}; "
    "img-src data: blob:; connect-src 'none'; form-action 'none'; base-uri 'none'"
)


def block_hashes(html, tag):
    # The browser hashes the exact text between the tags, after the HTML parser
    # turns CRLF into LF.
    bodies = re.findall(r"<%s>(.*?)</%s>" % (tag, tag), html, re.S)
    return ["'sha256-%s'" % base64.b64encode(
        hashlib.sha256(b.replace("\r\n", "\n").encode("utf-8")).digest()).decode()
        for b in bodies]


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    check = "--check" in sys.argv
    path = args[0] if args else "index.html"
    with open(path, encoding="utf-8", newline="") as f:
        html = f.read()
    scripts, styles = block_hashes(html, "script"), block_hashes(html, "style")
    # Only bare <script> and <style> tags are expected. Tags with attributes
    # would not be hashed here, so refuse rather than produce a broken page.
    if re.search(r"<script\s+[^>]*>|<style\s+[^>]*>", html):
        sys.exit("Found <script ...> or <style ...> with attributes; use bare tags.")
    csp = CSP_TEMPLATE.format(scripts=" ".join(scripts), styles=" ".join(styles))
    meta = re.compile(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")')
    m = meta.search(html)
    if not m:
        sys.exit("No CSP meta tag found.")
    if m.group(2) == csp:
        print("CSP hashes are up to date (%d scripts, %d styles)." % (len(scripts), len(styles)))
        return
    if check:
        print("CSP hashes are OUT OF DATE. Run: python tools/update-csp-hashes.py %s" % path)
        sys.exit(1)
    html = html[:m.start(2)] + csp + html[m.end(2):]
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(html)
    print("Updated CSP: %d script hashes, %d style hashes." % (len(scripts), len(styles)))


if __name__ == "__main__":
    main()
