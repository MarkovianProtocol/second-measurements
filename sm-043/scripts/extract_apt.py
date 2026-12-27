"""Extract the 'Installed apt packages' table from each Ubuntu Readme at its deploy-finish commit.
Deploy events come from SM-041 out/match.csv (readme_commit, readme_url). Output: data/apt_tables.json"""
import csv, json, re, subprocess, sys
B = "/Users/colinwinter/second-measurements/runner/"
GIT = B + "sm041/data/runner-images.git"
PATH = {"ubuntu20": "images/ubuntu/Ubuntu2004-Readme.md", "ubuntu22": "images/ubuntu/Ubuntu2204-Readme.md",
        "ubuntu24": "images/ubuntu/Ubuntu2404-Readme.md", "ubuntu26": "images/ubuntu/Ubuntu2604-Readme.md",
        "ubuntu22-arm64": "images/ubuntu/Ubuntu2204-Arm64-Readme.md", "ubuntu24-arm64": "images/ubuntu/Ubuntu2404-Arm64-Readme.md",
        "ubuntu26-arm64": "images/ubuntu/Ubuntu2604-Arm64-Readme.md", "ubuntu-slim": "images/ubuntu-slim/ubuntu-slim-Readme.md"}
out = []
for r in csv.DictReader(open(B + "sm041/out/match.csv")):
    img = r["image"]
    if img not in PATH or not r["readme_url"]: continue
    h = r["readme_url"].rsplit("/", 1)[1]
    try:
        txt = subprocess.run(["git", "--git-dir", GIT, "show", f"{h}:{PATH[img]}"], capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError as e:
        out.append(dict(image=img, version=r["version"], commit=h, deploy=r["readme_commit"], error=e.stderr.strip())); continue
    m = re.search(r"Image Version:\s*([0-9.]+)", txt)
    os_ = re.search(r"OS Version:\s*([^\n]+)", txt)
    pk = {}
    sec = re.search(r"#+\s*Installed apt packages\s*\n(.*?)(?:\n#|\Z)", txt, re.S)
    if sec:
        for line in sec.group(1).splitlines():
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) == 2 and c[0] not in ("Name", "") and not c[0].startswith("-"):
                pk[c[0].replace("\\", "")] = c[1].replace("\\", "")
    out.append(dict(image=img, version=r["version"], readme_version=m.group(1) if m else None, os=os_.group(1).strip() if os_ else None,
                    commit=h, deploy=r["readme_commit"], reverted=int(r["readme_reverted"]), packages=pk))
json.dump(out, open(B + "sm043/data/apt_tables.json", "w"), indent=1)
print(len(out), "errors", sum(1 for x in out if "error" in x), "no-table", sum(1 for x in out if not x.get("packages")))
