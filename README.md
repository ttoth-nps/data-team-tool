# data-team-tool

NPS Data Team Form Tool: turns a Mastery Connect student-level export into a completed data team form (.docx). Everything runs in the browser from the single file `index.html`; no data leaves the computer.

## How it is built

- `index.html` holds the whole tool: the page, the tool's own script, SheetJS (reads the export), JSZip (writes the .docx) and the Word template as base64 (`window.FORM_GHS`).
- A Content-Security-Policy meta tag blocks all network access and allows only the exact inline scripts and styles the page ships with, identified by SHA-256 hashes.

## Maintenance

### After any change to a `<script>` or `<style>` block

The CSP hashes must match the code exactly, or the browser refuses to run the changed block. Recompute them, then commit:

```
python tools/update-csp-hashes.py index.html
python tools/update-csp-hashes.py --check index.html   # verify only; exit code 1 if out of date
```

Keep `<script>` and `<style>` tags bare (no attributes) and do not add inline event handlers (`onclick=` and similar); the CSP blocks them by design.

### Updating SheetJS

npm's `xlsx` package stops at 0.18.5, which has known vulnerabilities (CVE-2023-30533, CVE-2024-22363). Current versions are published only on the SheetJS CDN.

1. Download `https://cdn.sheetjs.com/xlsx-<version>/package/dist/xlsx.full.min.js` (0.20.3 or later).
2. Replace the contents of the first `<script>` block in `index.html` with the file's contents.
3. Run `python tools/update-csp-hashes.py index.html`.
4. Run a test export through the page and confirm the summary and the downloaded form look right.

Record the version and the file's SHA-256 in the commit message.
