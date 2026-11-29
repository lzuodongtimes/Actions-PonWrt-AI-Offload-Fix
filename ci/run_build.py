import base64, gzip, hashlib, io, os, subprocess, sys, yaml

CFG = os.environ["CFG"]
WS = os.environ["GITHUB_WORKSPACE"]
P = [
 ("952-net-airoha-bridge-zero-vlan.patch", "952.b64.txt", False,
  "01e3c099f8a2c89188e9a869c0ab92fe440ffab090157a9173f6d075247392c5"),
 ("953-net-airoha-nft-vlan-host-order.patch", "953.b64.txt", True,
  "d1eec287569b8456eb2b2e82f0ba9cd1d5d69f8a9b574925403c2c3181a64480"),
 ("954-net-airoha-bridge-lan-no-tag.patch", "954.b64.txt", True,
  "8d964675c68406930d478acdc88400539327f9191d30dd907d8f397f2f0ad1c9"),
]
SUBS = {
 "matrix.config_name": CFG,
 "github.workspace": WS,
 "github.repository": os.environ.get("GITHUB_REPOSITORY", ""),
 "github.run_number": os.environ.get("GITHUB_RUN_NUMBER", ""),
 "github.token": os.environ.get("GH_TOKEN", ""),
}

def load(fn, gz, sha):
    raw = base64.b64decode(io.open(os.path.join(WS, "patches", fn)).read())
    if gz:
        raw = gzip.decompress(raw)
    assert hashlib.sha256(raw).hexdigest() == sha, fn + " corrupted"
    print("%s ok: %d bytes" % (fn, len(raw)), flush=True)
    return raw

PAY = [load(fn, gz, sha) for _, fn, gz, sha in P]

wf = yaml.safe_load(io.open(os.path.join(WS, ".github/workflows/build.yml"), encoding="utf-8"))
for i, s in enumerate(wf["jobs"]["build"]["steps"]):
    if i in (0, 14) or "run" not in s:
        print("-- skip step %d" % i, flush=True)
        continue
    txt = s["run"]
    for k, v in SUBS.items():
        txt = txt.replace("${{ " + k + " }}", v)
    if "$ {{" in txt:
        print("!! unrendered expression in step %d" % i, flush=True)
        sys.exit(1)
    env = dict(os.environ)
    env.update({k: str(v) for k, v in (s.get("env") or {}).items()})
    p = "/tmp/step%02d.sh" % i
    io.open(p, "w").write(txt)
    print("== step %d: %s" % (i, (s.get("name") or "")[:60]), flush=True)
    rc = subprocess.call(["bash", "-eo", "pipefail", p], cwd=WS, env=env)
    if rc:
        print("step %d FAILED rc=%d" % (i, rc), flush=True)
        sys.exit(rc)
    if i == 7:
        d = "/tmp/pw/target/linux/airoha/patches-6.18"
        os.makedirs(d, exist_ok=True)
        for (name, _, _, _), raw in zip(P, PAY):
            io.open(os.path.join(d, name), "wb").write(raw)
            print("dropped " + name, flush=True)
print("ALL STEPS OK", flush=True)
