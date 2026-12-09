import re, urllib.request, urllib.parse, collections
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0 Safari/537.36"}
found, seen, q = {}, set(), collections.deque(["https://www.vedp.org/", "https://www.vedp.org/incentives", "https://www.vedp.org/industry/data-centers"])
while q and len(seen) < 150:
    u = q.popleft()
    if u in seen: continue
    seen.add(u)
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r: f, t = r.geturl(), r.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"::notice title=fail::{u} {str(e)[:80]}"); continue
    for h in re.findall(r'href="([^"#]+)"', t):
        a = urllib.parse.urljoin(f, h).split("?")[0]
        if "vedp.org" not in a: continue
        if "data-center" in a.lower() or "datacenter" in a.lower(): found[a] = u
        if a not in seen and not a.lower().endswith(".pdf"): q.append(a)
print(f"::notice title=crawled::{len(seen)} pages")
for i, a in enumerate(sorted(found)): print(f"::notice title=match {i}::{a} (from {found[a]})")
