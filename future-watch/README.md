# Future Watch

A standalone static site (HTML, CSS, JavaScript; no build step). Five dropdown menus hold 42 topic links, and there are 17 working tools that run entirely in the visitor's browser.

- `menu.js`: the one list (`MENU`) that sets every menu label and destination, plus the dropdown behaviour for mouse, touch and keyboard.
- `index.html`: the homepage, with every tool listed by category.
- `data-centers.html`, `consumer-financial-security.html`, `ai-cybersecurity.html`, `ai-surveillance-tracking.html`, `social-media.html`: the topic sections with sources.
- Tool pages (`scam-checker.html`, `hacked-account.html`, ...) and their scripts; `tools-common.js` holds shared helpers, `checklists.js` the checklist tools.
- `styles.css`: the shared styles.
- `_build/`: Python scripts that generate the pages (`python3 _build/tools_build.py`) and check every external link (`python3 _build/check_links.py`).

Run locally:

```bash
cd future-watch && python3 -m http.server 8080
```

Then open http://localhost:8080/.
