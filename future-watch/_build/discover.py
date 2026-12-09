"""One-off: crawl FTC sites to find current URLs for moved pages. Prints GitHub notices."""
import re, ssl, urllib.request, urllib.parse, collections
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0 Safari/537.36"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r:
        return r.geturl(), r.read().decode("utf-8", "replace")
KEYS = ["scammed", "shopping", "lost", "stolen", "disput", "phish", "hack", "voice-clon", "voice clon", "12.5", "125-billion", "losses-fraud"]
found = {}
def crawl(starts, host, limit):
    seen, q = set(), collections.deque(starts)
    while q and len(seen) < limit:
        u = q.popleft()
        if u in seen: continue
        seen.add(u)
        try: final, t = get(u)
        except Exception as e:
            print(f"::notice title=fetch fail::{u} {str(e)[:100]}"); continue
        if len(seen) <= 3: print(f"::notice title=fetched::{u} -> {final} len={len(t)} hrefs={len(re.findall('href=', t))} sample={re.findall(r'href=.([^ >]{5,60})', t)[20:26]}")
        for h in re.findall(r'href="([^"#]+)"', t):
            a = urllib.parse.urljoin(final, h).split("?")[0]
            if urllib.parse.urlparse(a).netloc != host: continue
            low = a.lower()
            if any(k in low for k in KEYS): found[a] = u
            if a not in seen and not re.search(r"\.(pdf|jpg|png|zip)$", low) and "/es/" not in low and "/node/" not in low:
                q.append(a)
    return len(seen)
n1 = crawl(["https://consumer.ftc.gov/", "https://consumer.ftc.gov/features/imposter-scams", "https://consumer.ftc.gov/articles/job-scams",
            "https://consumer.ftc.gov/shopping-and-donating", "https://consumer.ftc.gov/identity-theft-and-online-security", "https://consumer.ftc.gov/scams",
            "https://consumer.ftc.gov/credit-loans-and-debt"], "consumer.ftc.gov", 260)
n2 = crawl(["https://www.ftc.gov/news-events/news/press-releases", "https://www.ftc.gov/news-events/contests",
            "https://www.ftc.gov/news-events/data-visualizations/data-spotlight", "https://www.ftc.gov/news-events/topics/consumer-protection-topics/voice-cloning"], "www.ftc.gov", 120)
print(f"::notice title=crawled::{n1} consumer pages, {n2} ftc pages, {len(found)} matches")
items = sorted(found)
for i in range(0, len(items), 5):
    print(f"::notice title=match {i}::" + " | ".join(items[i:i+5]))
