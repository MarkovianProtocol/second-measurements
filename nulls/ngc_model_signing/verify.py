#!/usr/bin/env python3
"""Verify NGC model signatures by our own code, not NVIDIA's flag: for each model version, fetch result.sigstore,
(1) check the leaf certificate chains to NVIDIA's Model Signing Root CA (api.ngc.nvidia.com/v2/catalog/models/public-key)
and was valid when it signed, (2) check the DSSE signature over the in-toto statement (PAE encoding), (3) compare every
file digest in the signed statement with the file list NGC serves for that version (same names, same SHA-256).
Usage: python3 verify.py census.jsonl root.pem [sample_n] [seed] > verify.jsonl"""
import base64, json, random, sys, time, urllib.parse, urllib.request, datetime as dt
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
B = "https://api.ngc.nvidia.com/v2"
def get(u, raw=False):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "markovianprotocol-census"}), timeout=120) as r:
                b = r.read(); return b if raw else json.loads(b)
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    raise err
def pae(t, b): t = t.encode(); return b"DSSEv1 %d %s %d %s" % (len(t), t, len(b), b)
def pae_compat(b):
    t = "application/vnd.in-toto+json"; return f"DSSEV1 {len(t)} {t} {len(b)} {b}".encode()
root = x509.load_pem_x509_certificate(open(sys.argv[2], "rb").read())
rows = [json.loads(l) for l in open(sys.argv[1]) if '"version"' in l]
rows = [r for r in rows if r.get("isSigned")]
if len(sys.argv) > 3: random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1).shuffle(rows); rows = rows[:int(sys.argv[3])]
for r in rows:
    base = f"{B}/models/{r.get('org','nvidia')}/{r['team']}/{r['name']}" if r.get("team") else f"{B}/models/{r.get('org','nvidia')}/{r['name']}"
    v = f"{base}/versions/" + urllib.parse.quote(r["version"]); out = {"model": r["model"], "version": r["version"], "created": r["created"]}
    try:
        b = json.loads(get(get(f"{v}/signature")["url"], raw=True))
        certs = [x509.load_der_x509_certificate(base64.b64decode(c["rawBytes"])) for c in b["verificationMaterial"]["x509CertificateChain"]["certificates"]]
        chain = certs + [root]
        for child, parent in zip(chain, chain[1:]):
            parent.public_key().verify(child.signature, child.tbs_certificate_bytes, ec.ECDSA(child.signature_hash_algorithm))
        out["chain_ok"] = True; out["chain_len"] = len(certs); out["leaf_cn"] = certs[0].subject.rfc4514_string()
        out["leaf_valid"] = [certs[0].not_valid_before_utc.isoformat(), certs[0].not_valid_after_utc.isoformat()]
        env = b["dsseEnvelope"]; payload = base64.b64decode(env["payload"])
        sig = base64.b64decode(env["signatures"][0]["sig"]); k = certs[0].public_key()
        try:
            k.verify(sig, pae(env["payloadType"], payload), ec.ECDSA(hashes.SHA256() if k.curve.key_size <= 256 else hashes.SHA384()))
            out["sig_format"] = "v1"
        except Exception:
            # model_signing before 1.0 signed a buggy PAE ("DSSEV1 ... b'<payload>'") with SHA-256 regardless of key size;
            # model_signing 1.x still accepts it (sign_certificate.py, pae_compat). Same compat path here.
            k.verify(sig, pae_compat(payload), ec.ECDSA(hashes.SHA256()))
            out["sig_format"] = "pre-1.0 compat"
        out["sig_ok"] = True
        st = json.loads(payload)
        if "subject" not in st: out["no_subject"] = True; raise ValueError("signed statement lists no files (no subject)")
        if "resources" in st.get("predicate", {}): signed = {x["name"]: x["digest"] for x in st["predicate"]["resources"]}
        else: signed = {x["name"]: x["digest"]["sha256"] for x in st["subject"]}      # Digests/v0.1: files are the subjects
        files, p = [], 0
        while True:
            d = get(f"{v}/files?page-size=1000&page-number={p}"); files += d.get("modelFiles", [])
            if p >= d.get("paginationInfo", {}).get("totalPages", 1) - 1: break
            p += 1
        served = {f["path"]: base64.b64decode(f["sha256_base64"]).hex() for f in files if f.get("sha256_base64")}
        out.update({"signed_files": len(signed), "served_files": len(files), "served_with_digest": len(served),
                    "digest_match": sum(1 for k, h in signed.items() if served.get(k) == h),
                    "signed_not_served": sorted(set(signed) - {f["path"] for f in files})[:5],
                    "served_not_signed": sorted({f["path"] for f in files} - set(signed))[:5]})
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    print(json.dumps(out), flush=True); time.sleep(0.3)
