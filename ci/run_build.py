import base64, hashlib, io, os, subprocess, sys, yaml

CFG = os.environ["CFG"]
WS = os.environ["GITHUB_WORKSPACE"]
SHA = "01e3c099f8a2c89188e9a869c0ab92fe440ffab090157a9173f6d075247392c5"
SUBS = {
    "matrix.config_name": CFG,
    "github.workspace": WS,
    "github.repository": os.environ.get("GITHUB_REPOSITORY", ""),
    "github.run_number": os.environ.get("GITHUB_RUN_NUMBER", ""),
    "github.token": os.environ.get("GH_TOKEN", ""),
}

wf = yaml.safe_load(io.open(os.path.join(WS, ".github/workflows/build.yml"), encoding="utf-8"))
steps = wf["jobs"]["build"]["steps"]
raw = base64.b64decode(io.open(os.path.join(WS, "patches/952.b64.txt")).read().strip())
assert hashlib.sha256(raw).hexdigest() == SHA, "952 payload corrupted"
print("952 payload ok: %d bytes" % len(raw), flush=True)

for i, s in enumerate(steps):
    if i in (0, 14) or "run" not in s:
        print("-- skip step %d (%s)" % (i, s.get("uses") or s.get("name")), flush=True)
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
        io.open(d + "/952-net-airoha-bridge-zero-vlan.patch", "wb").write(raw)
        print("952 patch dropped into %s" % d, flush=True)
print("ALL STEPS OK", flush=True)
