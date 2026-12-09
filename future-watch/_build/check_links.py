"""Check every external link in the Future Watch pages and scripts.

Run: python3 future-watch/_build/check_links.py
Exit code 1 if any link is broken (404/410, DNS failure, or other 4xx/5xx that a
normal browser request would also get). Sites that refuse automated requests
(401/403/429/999) are reported as "blocked", not broken, because they usually
work in a browser.
"""
import concurrent.futures, pathlib, re, sys, urllib.request, urllib.error, ssl, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = ("fonts.googleapis.com", "fonts.gstatic.com", "api.pwnedpasswords.com", "example-tracker", "openstreetmap.org/?mlat")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
GH = len(sys.argv) > 1 and sys.argv[1] == "--github"


def collect():
    urls = {}
    for f in sorted(list(ROOT.glob("*.html")) + list(ROOT.glob("*.js"))):
        for u in re.findall(r"https?://[^\s\"'<>`)]+", f.read_text()):
            u = html.unescape(u).rstrip(".,;")
            if "${" in u or any(s in u for s in SKIP):
                continue
            urls.setdefault(u, f.name)
    return urls


def check(u):
    ctx = ssl.create_default_context()
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(u, method=method, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
                return "ok", r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 404, 405, 429, 501, 503):
                continue  # many servers mishandle HEAD; retry with GET
            if e.code in (401, 403, 429, 999):
                return "blocked", e.code, u
            return "broken", e.code, u
        except Exception as e:  # DNS, TLS, timeout
            if method == "HEAD":
                continue
            return "broken", type(e).__name__ + ": " + str(e)[:80], u
    return "broken", "unknown", u


def main():
    urls = collect()
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        results = dict(zip(urls, ex.map(check, urls)))
    broken = 0
    for u, (state, code, final) in sorted(results.items(), key=lambda kv: kv[1][0]):
        moved = f" -> {final}" if final != u else ""
        print(f"{state.upper():8} {code}  {u}{moved}  [{urls[u]}]")
        if state == "broken":
            broken += 1
            if GH:
                print(f"::error file=future-watch/{urls[u]},title=Broken link::{u} ({code})")
        elif state == "blocked" and GH:
            print(f"::warning file=future-watch/{urls[u]},title=Link blocked automated check::{u} ({code})")
    print(f"\n{len(urls)} links: {len(urls) - broken} reachable or blocked-by-site, {broken} broken")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
