"""smcheck list | smcheck run SM-015 [--dir DIR]

Runs one of our recheck scripts in a working folder of its own (default ~/.smcheck/<paper>/) and prints its result line.
The scripts are the same files we run on schedule; results also append to <dir>/history/<paper>.jsonl."""
import argparse, os, shutil, subprocess, sys

CHECKS = {   # self-contained checks: public data in, one JSON line out
    "sm-001": ("Google Pixel binary-transparency log vs Pixel factory images", ""),
    "sm-005": ("Meta Private Processing revocation-list cadence on Cloudflare Plexi", ""),
    "sm-007": ("Docker Official Images: attestations and signatures", "slow: samples 300 images"),
    "sm-008": ("Kernel and other CVEs: do they carry CISA's SSVC answers?", ""),
    "sm-012": ("CCADB: root CAs with audits older than 15 months, by browser store", ""),
    "sm-013": ("Federal .gov DNSSEC: unsigned, broken and SHA-1 domains", "needs dig"),
    "sm-014": ("RPKI manifests past nextUpdate (registro.br)", "needs: pip install asn1crypto"),
    "sm-015": ("Apple and Chrome Certificate Transparency log lists", ""),
    "sm-016": ("EPA Toxics Release Inventory late filings", ""),
    "sm-023": ("Ubuntu critical kernel CVE release times", ""),
}

def _script(pid):
    import smcheck.checks as c   # rechecks/ installed as smcheck.checks (no __init__.py: read its folder directly)
    for base in getattr(c, "__path__", []):
        f = os.path.join(base, pid.replace("-", "") + ".py")
        if os.path.exists(f): return f
    raise FileNotFoundError(pid)

def main(argv=None):
    ap = argparse.ArgumentParser(prog="smcheck", description="Rerun Second Measurements rechecks (markovianprotocol.com/measurements)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="checks you can run")
    r = sub.add_parser("run", help="run one check"); r.add_argument("paper"); r.add_argument("--dir", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "list":
        for k, (what, note) in CHECKS.items():
            print(f"{k.upper()}  {what}" + (f"  [{note}]" if note else ""))
        print("\nPaper, data and method for each: https://markovianprotocol.com/measurements/<paper>.html"); return 0
    pid = a.paper.lower()
    if pid not in CHECKS:
        print(f"unknown or not self-contained: {a.paper}. Try: smcheck list", file=sys.stderr); return 2
    work = a.dir or os.path.join(os.path.expanduser("~"), ".smcheck", pid)
    os.makedirs(os.path.join(work, "history"), exist_ok=True)
    src = _script(pid); dst = os.path.join(work, os.path.basename(src)); shutil.copyfile(src, dst)
    print(f"# {pid.upper()}: {CHECKS[pid][0]}  (working folder {work})", file=sys.stderr)
    return subprocess.call([sys.executable, dst], cwd=work)

if __name__ == "__main__":
    sys.exit(main())
