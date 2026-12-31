#!/usr/bin/env python3
"""시드 파일 생성기. 패키지 매니저로 lock 을 만든 뒤, 매니페스트만 범위(^)로 바꾼다.
lock 은 낮은 버전 그대로라 'lock 을 읽었는가'가 결과 버전으로 드러난다. 설치 스크립트는 실행하지 않는다."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMON = {"mkdirp": "0.5.1", "@sideway/formula": "3.0.0", "is-number": "7.0.0"}
DEV = {"ansi-regex": "5.0.0"}
YB = ["npx", "-y", "@yarnpkg/cli-dist@4.9.2"]
F = {  # 폴더: (lodash 버전, lock 파일, 생성 명령, 고정 설치 확인 명령)
 "npm-lock-v3":    ("4.17.20", "package-lock.json", ["npm","install","--package-lock-only","--ignore-scripts","--lockfile-version=3"], ["npm","ci","--dry-run","--ignore-scripts"]),
 "npm-lock-v1":    ("4.17.19", "package-lock.json", ["npm","install","--package-lock-only","--ignore-scripts","--lockfile-version=1"], ["npm","ci","--dry-run","--ignore-scripts"]),
 "npm-shrinkwrap": ("4.17.15", "npm-shrinkwrap.json", ["npm","install","--package-lock-only","--ignore-scripts","--lockfile-version=3"], ["npm","ci","--dry-run","--ignore-scripts"]),
 "npm-nolock":     ("4.17.14", None, None, None),
 "yarn-classic":   ("4.17.11", "yarn.lock", ["yarn","install","--ignore-scripts","--no-progress"], ["yarn","install","--frozen-lockfile","--ignore-scripts","--no-progress"]),
 "yarn-berry":     ("4.17.13", "yarn.lock", YB+["install","--mode=update-lockfile"], YB+["install","--immutable","--mode=skip-build"]),
 "pnpm":           ("4.17.5",  "pnpm-lock.yaml", ["pnpm","install","--lockfile-only","--ignore-scripts"], ["pnpm","install","--frozen-lockfile","--ignore-scripts"]),
 "bun":            ("4.17.10", "bun.lock", ["bun","install","--lockfile-only","--ignore-scripts"], ["bun","install","--frozen-lockfile","--ignore-scripts"]),
}
def run(c, d):
    e = dict(os.environ, YARN_ENABLE_SCRIPTS="false", YARN_ENABLE_TELEMETRY="0", CI="")
    r = subprocess.run(c, cwd=d, env=e, capture_output=True, text=True, timeout=120)
    return r.returncode, (r.stdout + r.stderr)[-500:]
def pj(name, lod, caret):
    f = (lambda v: "^" + v) if caret else (lambda v: v)
    return {"name": "qa-pkg-js-" + name, "version": "1.0.0", "private": True, "license": "MIT",
            "dependencies": {k: f(v) for k, v in {"lodash": lod, **COMMON}.items()}, "devDependencies": {k: f(v) for k, v in DEV.items()}}
def wr(p, o): open(p, "w").write(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
def main():
    for n, (lod, lock, gen, chk) in F.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        d = f"{ROOT}/{n}"; os.makedirs(d, exist_ok=True)
        wr(f"{d}/package.json", pj(n, lod, False))
        if n == "yarn-berry": open(f"{d}/.yarnrc.yml", "w").write("nodeLinker: node-modules\nenableScripts: false\n"); open(f"{d}/yarn.lock", "a").close()
        if not lock: print(n, "no lock"); continue
        c, o = run(gen, d)
        if c: print(n, "GENERATE FAILED", o); continue
        if lock == "npm-shrinkwrap.json": os.replace(f"{d}/package-lock.json", f"{d}/{lock}")
        p = json.load(open(f"{d}/package.json")); extra = {k: v for k, v in p.items() if k == "packageManager"}
        wr(f"{d}/package.json", {**pj(n, lod, True), **extra})
        s = open(f"{d}/{lock}").read(); D = {"lodash": lod, **COMMON, **DEV}
        if lock.endswith(".json"):
            j = json.loads(s); q = (j.get("packages") or {}).get("")
            if q:
                for g in ("dependencies", "devDependencies"): q[g] = {k: "^" + v for k, v in q[g].items()}
            s = json.dumps(j, indent=2) + "\n"
        for k, v in D.items():
            a, b = re.escape(k), re.escape(v)
            if n == "yarn-classic": s = re.sub(rf'^("?){a}@{b}("?):$', rf'\g<1>{k}@^{v}\g<2>:', s, flags=re.M)
            if n == "yarn-berry":
                s = re.sub(rf'^"{a}@npm:{b}":$', f'"{k}@npm:^{v}":', s, flags=re.M)
                s = re.sub(rf'^(    "?{a}"?: "?npm:){b}("?)$', rf'\g<1>^{v}\g<2>', s, flags=re.M)
            if n == "pnpm": s = re.sub(rf"^(      '?{a}'?:\n        specifier: ){b}$", rf"\g<1>^{v}", s, flags=re.M)
            if n == "bun": s = re.sub(rf'^(        "{a}": "){b}(",?)$', rf'\g<1>^{v}\g<2>', s, flags=re.M)
        open(f"{d}/{lock}", "w").write(s); before = s
        c, o = run(chk, d); same = open(f"{d}/{lock}").read() == before
        print(n, "frozen check", "OK" if c == 0 else "FAILED " + o, "| lock unchanged", same)
main()
