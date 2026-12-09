"""One-off: find current URLs for moved pages via sitemaps. Prints GitHub notices."""
import re, ssl, urllib.request, gzip
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0 Safari/537.36"}
def get(u, verify=True):
    ctx = ssl.create_default_context()
    if not verify:
        ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40, context=ctx) as r:
        b = r.read()
        if b[:2] == b"\x1f\x8b": b = gzip.decompress(b)
        return r.status, r.geturl(), b.decode("utf-8", "replace")
def locs(u, depth=0):
    try: _, _, t = get(u)
    except Exception as e:
        print(f"::notice title=sitemap error::{u} {e}"); return []
    out = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", t)
    if "<sitemapindex" in t and depth < 2:
        allu = []
        for s in out: allu += locs(s, depth + 1)
        return allu
    return out
WANT = {
  "consumer.ftc.gov": ["scammed", "online-shopping", "shopping", "lost-or-stolen", "disputing", "phishing", "hacked", "credit-card-dispute"],
  "www.ftc.gov": ["voice-cloning", "2025/03/new-ftc-data", "losses-fraud-125"],
}
for host, keys in WANT.items():
    urls = locs(f"https://{host}/sitemap.xml")
    print(f"::notice title={host} sitemap::{len(urls)} urls")
    hits = sorted({u for u in urls if any(k in u for k in keys)})
    for i in range(0, len(hits), 6):
        print(f"::notice title={host} matches {i}::" + " | ".join(hits[i:i+6]))
for u in ["https://oig.justice.gov/sites/default/files/archive/special/s0601/final.pdf",
          "https://oig.justice.gov/special/s0601/final.pdf",
          "https://www.ilga.gov/legislation/ilcs/ilcs3.asp?ActID=3004&ChapterID=57",
          "https://www.ilga.gov/Legislation/ILCS/Articles?ActID=3004&ChapterID=57",
          "https://consumer.ftc.gov/articles/how-recover-your-hacked-email-or-social-media-account",
          "https://consumer.ftc.gov/node/77389"]:
    for v in (True, False):
        try:
            s, f, t = get(u, v); m = re.search(r"<title>(.*?)</title>", t, re.S)
            print(f"::notice title=probe verify={v}::{u} -> {s} {f} {(m.group(1).strip()[:90] if m else '')}"); break
        except Exception as e:
            if not v: print(f"::notice title=probe fail::{u} {str(e)[:120]}")
