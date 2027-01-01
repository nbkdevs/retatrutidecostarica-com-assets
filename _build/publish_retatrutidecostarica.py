#!/usr/bin/env python3
import fcntl
import argparse, datetime, json, os, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

BASE = Path("/workspace/softrank/peptides-bulk/retatrutidecostarica.com")
JAVA_HOME = "/home/box/sdk/jdk-17.0.21+9"
ENV = os.environ.copy()
ENV["JAVA_HOME"] = JAVA_HOME
ENV["DOCKERHUB_USER"] = "iamnazzal"
ENV["PATH"] = (
    f"{JAVA_HOME}/bin:/home/box/.local/bin:/home/box/mm/root/envs/tools/bin:"
    f"/workspace/tools/flutter/bin:/home/box/dart-sdk/bin:/home/box/.pub-cache/bin:"
    f"/home/box/.cargo/bin:/usr/local/bin:{ENV.get('PATH', '')}"
)

def log(msg):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S %Z")
    print(f"[{ts}] {msg}", flush=True)

def run(cmd, cwd=None, timeout=240, inp=None, extra_env=None):
    env = ENV.copy()
    if extra_env:
        env.update(extra_env)
    p = subprocess.run(cmd, cwd=cwd, env=env, input=inp, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout or "") + ("\n" + p.stderr if p.stderr else "")
    out = re.sub(r"https://[^@\s]+@", "https://***@", out)
    return p.returncode, out.strip()

REPOS = [
    {
        "name": "aliquot-dilution-bench",
        "homepage": "https://retatrutidecostarica.com/",
        "desc": "Analytical laboratory stock concentration, working aliquot transfer, and serial dilution planner (Node.js, Python, Go).",
        "tag": "v1.0.0",
    },
    {
        "name": "lyo-stability-planner",
        "homepage": "https://retatrutidecostarica.com/",
        "desc": "Lyophilized and reconstituted laboratory reagent stability planner, freeze-thaw tracker, and shelf-life estimator.",
    },
    {
        "name": "cr-coa-purity-verifier",
        "homepage": "https://retatrutidecostarica.com/about-us/",
        "desc": "Analytical Certificate of Analysis (COA) verifier for HPLC purity %, MS ppm mass accuracy, and net vial mass variance.",
    },
    {
        "name": "coldbox-transit-log",
        "homepage": "https://retatrutidecostarica.com/our-locations/",
        "desc": "Cold-chain 2-8 C shipment excursion evaluator, Arrhenius MKT calculator, and lab vial bulk-tier estimator.",
        "tag": "v1.0.0",
    },
    {
        "name": "cr-lab-reagent-qa-guide",
        "homepage": "https://retatrutidecostarica.com/",
        "desc": "Laboratory reference for receiving research reagents, reviewing certificates of analysis, calculating dilutions, and recording storage.",
    },
]

def create_github_repo(name, desc, homepage):
    token = os.environ.get("GITHUB_TOKEN", "")
    payload = json.dumps({
        "name": name,
        "description": desc,
        "homepage": homepage,
        "private": False,
        "has_issues": True,
        "has_wiki": False,
    }).encode()
    req = urllib.request.Request(
        "https://api.github.com/user/repos",
        data=payload,
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "nbkdevs-publisher",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, "created"
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        if e.code == 422 and "already exists" in body:
            return 200, "exists"
        return e.code, body[:200]

def check_url(url, needle="retatrutidecostarica.com"):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            return {"http": resp.status, "has_link": needle in body}
    except Exception as e:
        return {"http": 0, "has_link": False, "err": str(e)[:120]}

def main():
    # Prevent concurrent or repeated publication runs.
    lock_file = open(BASE / "_build" / "publisher.lock", "a")
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("Another publisher is already running.")
    started_marker = BASE / "_build" / "publisher.started"
    if started_marker.exists() or (BASE / "publish-report.json").exists():
        sys.exit("This publication run has already started or completed; refusing to publish twice.")

    ap = argparse.ArgumentParser()
    ap.add_argument("--delay-seconds", type=int, default=6000)
    ap.add_argument("--gh-spacing", type=int, default=305)
    ap.add_argument("--start-at", default="2026-12-31T17:50:47+05:00")
    args = ap.parse_args()

    start_at = datetime.datetime.fromisoformat(args.start_at)
    log(f"Waiting until {start_at.isoformat()} before publishing; GitHub spacing {args.gh_spacing}s...")
    while True:
        remaining = (start_at - datetime.datetime.now(datetime.timezone.utc)).total_seconds()
        if remaining <= 0:
            break
        time.sleep(min(remaining, 60))

    started_marker.write_text(datetime.datetime.now().isoformat())
    report = {"started_at": datetime.datetime.now().isoformat(), "github": {}, "cli": {}, "verify": {}}
    token = os.environ.get("GITHUB_TOKEN", "")

    # 1. Create & push 5 GitHub repos spaced >= 5 min apart
    for i, r in enumerate(REPOS):
        if i > 0:
            log(f"Waiting {args.gh_spacing}s before next GitHub repo...")
            time.sleep(args.gh_spacing)
        rdir = BASE / r["name"]
        if r["name"] in {"lab-reagent-qa-skill", "coa-purity-verifier"}:
            raise RuntimeError("Refusing to publish to another client's repository")
        try:
            st, info = create_github_repo(r["name"], r["desc"], r["homepage"])
        except Exception as e:
            st, info = 0, type(e).__name__
        if st != 201 or info != "created":
            report["github"][r["name"]] = {
                "ok": False,
                "api": f"{st}:{info}",
                "url": f"https://github.com/nbkdevs/{r['name']}",
                "out": "Skipped push because a new repository was not created.",
            }
            log(f"GitHub {r['name']}: skipped ({st}:{info}); no push to existing or unverified repository")
            continue
        remote = f"https://nbkdevs:{token}@github.com/nbkdevs/{r['name']}.git"
        run(["git", "remote", "remove", "origin"], cwd=rdir)
        run(["git", "remote", "add", "origin", remote], cwd=rdir)
        rc, out = run(["git", "push", "-u", "origin", "main"], cwd=rdir)
        if rc == 0 and r.get("tag"):
            run(["git", "tag", "-f", r["tag"]], cwd=rdir)
            run(["git", "push", "origin", r["tag"]], cwd=rdir)
        # Strip token from remote URL in .git/config
        run(["git", "remote", "set-url", "origin", f"https://github.com/nbkdevs/{r['name']}.git"], cwd=rdir)
        url = f"https://github.com/nbkdevs/{r['name']}"
        report["github"][r["name"]] = {"ok": rc == 0, "api": f"{st}:{info}", "url": url, "out": out[-250:]}
        log(f"GitHub {r['name']}: ok={rc==0} ({st}:{info})")

    # 2. npm (Tool A)
    npmdir = BASE / "aliquot-dilution-bench/packages/npm"
    npmrc = npmdir / ".npmrc"
    try:
        npmrc.write_text(f"//registry.npmjs.org/:_authToken={os.environ.get('NPM_TOKEN', '')}\n", encoding="utf-8")
        rc, out = run(["npm", "publish", "--access", "public"], cwd=npmdir)
    finally:
        npmrc.unlink(missing_ok=True)
    report["cli"]["npm"] = {"ok": rc == 0, "url": "https://www.npmjs.com/package/aliquot-dilution-bench", "out": out[-300:]}
    log(f"npm: ok={rc==0}")

    # 3. PyPI (Tool A)
    pydir = BASE / "aliquot-dilution-bench/packages/pypi"
    shutil.rmtree(pydir / "dist", ignore_errors=True)
    rc_b, out_b = run(["python3", "-m", "build"], cwd=pydir)
    if rc_b == 0:
        files = [str(p) for p in (pydir / "dist").glob("*")]
        rc, out = run(["twine", "upload", "-u", "__token__", "-p", os.environ.get("PYPI_TOKEN", ""), "--non-interactive", *files], cwd=pydir)
    else:
        rc, out = rc_b, out_b
    report["cli"]["pypi"] = {"ok": rc == 0, "url": "https://pypi.org/project/aliquot-dilution-bench/", "out": out[-300:]}
    log(f"PyPI: ok={rc==0}")

    # 4. Go Packages (Tool A -> pkg.go.dev)
    rc, out = run(
        ["go", "list", "-m", "github.com/nbkdevs/aliquot-dilution-bench@v1.0.0"],
        cwd=BASE / "aliquot-dilution-bench",
        extra_env={"GOPROXY": "https://proxy.golang.org,direct"},
    )
    report["cli"]["go"] = {"ok": rc == 0, "url": "https://pkg.go.dev/github.com/nbkdevs/aliquot-dilution-bench", "out": out[-300:]}
    log(f"Go proxy: ok={rc==0}")

    # 5. crates.io (Tool C)
    rc, out = run(["cargo", "publish", "--token", os.environ.get("CARGO_REGISTRY_TOKEN", ""), "--allow-dirty"], cwd=BASE / "cr-coa-purity-verifier/packages/crates")
    report["cli"]["crates"] = {"ok": rc == 0, "url": "https://crates.io/crates/cr_coa_purity_verifier", "out": out[-300:]}
    log(f"crates.io: ok={rc==0}")

    # 6. pub.dev (Tool C)
    rc, out = run(["dart", "pub", "publish", "--force"], cwd=BASE / "cr-coa-purity-verifier/packages/pub")
    report["cli"]["pub"] = {"ok": rc == 0, "url": "https://pub.dev/packages/cr_coa_purity_verifier", "out": out[-300:]}
    log(f"pub.dev: ok={rc==0}")

    # 7. RubyGems (Tool D)
    gdir = BASE / "coldbox-transit-log/packages/rubygems"
    for old in gdir.glob("*.gem"):
        old.unlink()
    rc_b, out_b = run(["gem", "build", "coldbox_transit_log.gemspec"], cwd=gdir)
    if rc_b == 0:
        gem_file = str(next(gdir.glob("*.gem")))
        otp = os.environ.get("RUBYGEMS_OTP_NOW") or os.environ.get("GEM_OTP") or ""
        cmd = ["gem", "push", gem_file]
        if otp:
            cmd += ["--otp", otp]
        rc, out = run(cmd, cwd=gdir, timeout=60, inp="\n")
        Path(gem_file).unlink(missing_ok=True)
    else:
        rc, out = rc_b, out_b
    report["cli"]["rubygems"] = {"ok": rc == 0, "url": "https://rubygems.org/gems/coldbox_transit_log", "out": out[-300:]}
    log(f"RubyGems: ok={rc==0}")

    # 8. Docker Hub (Tool D via ocipush + README PATCH)
    ddir = BASE / "coldbox-transit-log/packages/docker"
    oci_cmd = [
        "/workspace/softrank/tools/ocipush/ocipush",
        "-base", "node:22-alpine",
        "-dir", str(ddir),
        "-dest", "iamnazzal/coldbox-transit-log",
        "-tags", "1.0.0,latest",
        "-cmd", "node /app/server.js",
        "-port", "8080",
        "-env", "NODE_ENV=production;PORT=8080",
        "-labels", "org.opencontainers.image.title=coldbox-transit-log;org.opencontainers.image.source=https://github.com/nbkdevs/coldbox-transit-log;org.opencontainers.image.url=https://retatrutidecostarica.com/our-locations/;org.opencontainers.image.licenses=MIT",
    ]
    rc, out = run(oci_cmd, cwd=BASE, timeout=240)
    readme_http = None
    if rc == 0:
        try:
            readme_txt = (ddir / "README.md").read_text(encoding="utf-8")
            lreq = urllib.request.Request(
                "https://hub.docker.com/v2/users/login/",
                data=json.dumps({"username": "iamnazzal", "password": os.environ["DOCKERHUB_TOKEN"]}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(lreq, timeout=30) as resp:
                jwt = json.loads(resp.read().decode())["token"]
            preq = urllib.request.Request(
                "https://hub.docker.com/v2/repositories/iamnazzal/coldbox-transit-log/",
                data=json.dumps({
                    "description": "Cold-chain 2-8 C excursion auditor and Arrhenius MKT calculator for labs",
                    "full_description": readme_txt,
                }).encode(),
                headers={"Content-Type": "application/json", "Authorization": f"JWT {jwt}"},
                method="PATCH",
            )
            with urllib.request.urlopen(preq, timeout=30) as resp:
                readme_http = resp.status
        except Exception as e:
            readme_http = f"ERR:{e}"
    report["cli"]["docker"] = {"ok": rc == 0, "url": "https://hub.docker.com/r/iamnazzal/coldbox-transit-log", "readme_http": readme_http, "out": out[-300:]}
    log(f"Docker Hub: ok={rc==0} readme_http={readme_http}")

    # 9. Hugging Face Static Space (Tool B)
    try:
        from huggingface_hub import HfApi
        hf_dir = BASE / "lyo-stability-planner/space"
        api = HfApi(token=os.environ["HF_TOKEN"])
        repo_id = "iamnazzal/lyo-stability-planner"
        api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="static", exist_ok=True, private=False)
        api.upload_folder(folder_path=str(hf_dir), repo_id=repo_id, repo_type="space", commit_message="Initial release of lyo-stability-planner")
        report["cli"]["hf"] = {"ok": True, "url": f"https://huggingface.co/spaces/{repo_id}"}
    except Exception as e:
        report["cli"]["hf"] = {"ok": False, "url": "https://huggingface.co/spaces/iamnazzal/lyo-stability-planner", "out": str(e)[-300:]}
    log(f"HF Space: ok={report['cli']['hf']['ok']}")

    # 10. GitHub Pages (Tool E)
    pages_url = "https://nbkdevs.github.io/cr-lab-reagent-qa-guide/"
    try:
        if not report["github"].get("cr-lab-reagent-qa-guide", {}).get("ok"):
            raise RuntimeError("Tool E repository was not pushed")
        req = urllib.request.Request(
            "https://api.github.com/repos/nbkdevs/cr-lab-reagent-qa-guide/pages",
            data=json.dumps({"build_type": "legacy", "source": {"branch": "main", "path": "/docs"}}).encode(),
            headers={
                "Authorization": f"token {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "nbkdevs-publisher",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            report["cli"]["github_pages"] = {"ok": resp.status in (200, 201), "url": pages_url, "http": resp.status}
    except Exception as e:
        report["cli"]["github_pages"] = {"ok": False, "url": pages_url, "out": str(e)[-300:]}
    log(f"GitHub Pages: ok={report['cli']['github_pages']['ok']}")

    # Verify live URLs
    time.sleep(15)
    for k, v in {**report["github"], **report["cli"]}.items():
        if v.get("ok") and v.get("url"):
            report["verify"][k] = check_url(v["url"])

    report["finished_at"] = datetime.datetime.now().isoformat()
    (BASE / "publish-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log("Publishing complete! Report saved to publish-report.json")

if __name__ == "__main__":
    main()
