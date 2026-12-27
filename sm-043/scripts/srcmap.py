"""Binary -> source package map per codename from Ubuntu release-pocket Packages.gz (main+universe, amd64),
restricted to the Readme package names. Virtual packages (no stanza) resolved via Provides. Output data/srcmap.json"""
import gzip, json, glob, os
B = "/Users/colinwinter/second-measurements/runner/sm043/"
names = set()
for x in json.load(open(B + "data/apt_tables.json")): names |= set(x["packages"])
out = {}
for c in ("focal", "jammy", "noble", "resolute"):
    m = {}; prov = {}
    for comp in ("main", "universe"):
        txt = gzip.open(B + f"data/raw/ubuntu_packages/{c}_{comp}_Packages.gz", "rt", errors="replace").read()
        for st in txt.split("\n\n"):
            f = {}
            for line in st.splitlines():
                if line[:1] in (" ", "\t") or ":" not in line: continue
                k, v = line.split(":", 1); f[k] = v.strip()
            p = f.get("Package")
            if not p: continue
            srcf = f.get("Source", p); src = srcf.split(" ")[0]; differs = "(" in srcf
            if p in names: m[p] = {"source": src, "release_version": f.get("Version"), "comp": comp, "binver_differs_from_source": differs}
            for pv in f.get("Provides", "").split(","):
                pv = pv.strip().split(" ")[0]
                if pv in names: prov.setdefault(pv, set()).add((p, src, differs))
    for n in names:
        if n not in m and n in prov: m[n] = {"source": sorted(prov[n])[0][1], "provider": sorted(prov[n])[0][0], "binver_differs_from_source": sorted(prov[n])[0][2], "virtual_via": sorted(prov[n]), "comp": "virtual"}
    out[c] = {k: (dict(v, virtual_via=[list(t) for t in v["virtual_via"]]) if "virtual_via" in v else v) for k, v in m.items()}
    print(c, len(m), "missing:", sorted(names - set(m)))
json.dump(out, open(B + "data/srcmap.json", "w"), indent=1)
