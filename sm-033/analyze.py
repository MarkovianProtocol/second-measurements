"""SM-033: of the security bugs listed in 2026 Chrome Releases posts, how many are still hidden, by days since their first listing.
Usage: python3 -I analyze.py data/fixes_2026.json data/visibility_20261207.jsonl 2026-12-07"""
import json, sys, collections, datetime as dt
F = {f["bug"]: f for f in json.load(open(sys.argv[1]))}
V = {}
for l in open(sys.argv[2]):
    r = json.loads(l); V[r["bug"]] = r["http"]
TODAY = dt.date.fromisoformat(sys.argv[3])
# libraries other projects depend on (Chrome's release-note exception): strict = third-party and shared libraries; broad adds V8, Skia, ANGLE, Dawn, PDFium, WebRTC
STRICT = ["ffmpeg", "libvpx", "libaom", "libwebp", "libjxl", "libavif", "dav1d", "freetype", "harfbuzz", "icu", "sqlite", "libxml", "libxslt", "libyuv", "libpng", "libjpeg", "zlib", "openh264", "lottie", "expat", "fontconfig", "libusb", "brotli", "woff", "ots", "libgav1", "opus", "libsrtp", "usrsctp", "crashpad", "mesa", "swiftshader", "llvm", "boringssl"]
BROAD = STRICT + ["angle", "skia", "dawn", "v8", "pdfium", "webrtc", "pdf"]
import re
def third(comp, lst): w = set(re.findall(r"[a-z0-9]+", comp.lower())); return any(k in w for k in lst)   # whole words ("mesa" must not match "IFrameSandbox")
google = lambda who: who.strip().lower().startswith("google")
rows = []
for b, f in F.items():
    if V.get(b) not in (200, 403): continue
    age = (TODAY - dt.date.fromisoformat(f["first_post"])).days
    rows.append(dict(f, hidden=V[b] == 403, age=age, google=google(f["reporter"]), third_strict=third(f["component"], STRICT), third_broad=third(f["component"], BROAD)))
def tab(sel, name):
    out = {}
    for lo, hi, lab in ((0, 30, "0-30 d"), (31, 60, "31-60 d"), (61, 98, "61-98 d"), (99, 10**6, "over 14 weeks")):
        s = [r for r in sel if lo <= r["age"] <= hi]; h = sum(r["hidden"] for r in s)
        out[lab] = (h, len(s), round(100 * h / len(s), 1) if s else None)
    return name, out
res = {"read": sys.argv[3], "unreadable": sum(1 for b in F if V.get(b) not in (200, 403)), "n": len(rows)}
for name, sel in (("all", rows), ("not third-party (strict)", [r for r in rows if not r["third_strict"]]), ("not third-party (broad)", [r for r in rows if not r["third_broad"]])):
    res[name] = tab(sel, name)[1]
old = [r for r in rows if r["age"] > 60 and not r["third_strict"]]
res["over 60 d, not third-party (strict)"] = {
    "by severity": {s: (sum(r["hidden"] for r in old if r["severity"] == s), sum(1 for r in old if r["severity"] == s)) for s in ("Critical", "High", "Medium", "Low")},
    "by reporter": {k: (sum(r["hidden"] for r in old if r["google"] == g), sum(1 for r in old if r["google"] == g)) for k, g in (("Google", True), ("external", False))},
    "by month of first listing": {m: (sum(r["hidden"] for r in old if r["first_post"][:7] == m), sum(1 for r in old if r["first_post"][:7] == m)) for m in sorted({r["first_post"][:7] for r in old})},
}
json.dump([r for r in rows if r["hidden"] and r["age"] > 30], open("hidden_over_30d.json", "w"), indent=0)
print(json.dumps(res, indent=1))
