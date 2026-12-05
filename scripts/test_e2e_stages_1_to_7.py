#!/usr/bin/env python3
"""End-to-end test and verification suite across Stages 1 to 7 on live Neo4j."""

from __future__ import annotations

import csv
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from neo4j_client import Neo4jHttpClient  # noqa: E402

PROHIBITED_SLOP_WORDS = (
    "delve",
    "foster",
    "leverage",
    "utilize",
    "facilitate",
    "empower",
    "streamline",
    "robust",
    "cutting-edge",
    "paradigm shift",
    "game changer",
    "tapestry",
    "realm",
    "beacon",
    "multifaceted",
    "meticulous",
    "intricate",
    "paramount",
    "transformative",
    "elevate",
    "embark",
    "supercharge",
    "harness",
    "ever-evolving",
)


@dataclass(frozen=True)
class StageCheck:
    stage: str
    verdict: str
    details: dict[str, Any]


def run_cmd(cmd: list[str], cwd: Path = ROOT_DIR, timeout: int = 90) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
        timeout=timeout,
    )


def run_cypher(cypher_rel_path: str) -> subprocess.CompletedProcess[str]:
    return run_cmd([sys.executable, "scripts/run_cypher.py", cypher_rel_path])


def find_browser_executable() -> Path | None:
    candidates = [
        Path("/opt/brave-bin/brave"),
        Path("C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe"),
    ]
    if local_app_data := os.environ.get("LOCALAPPDATA"):
        candidates.append(Path(local_app_data) / "BraveSoftware/Brave-Browser/Application/brave.exe")
    for path in candidates:
        if path.is_file():
            return path
    for name in ("brave", "brave-browser", "google-chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def count_pdf_pages(pdf_path: Path) -> int:
    if shutil.which("pdfinfo"):
        info = run_cmd(["pdfinfo", str(pdf_path)])
        m = re.search(r"Pages:\s+(\d+)", info.stdout)
        if m:
            return int(m.group(1))
    raw = pdf_path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page\b(?!s)", raw))


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def http_json(url: str, payload: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read().decode("utf-8"))


def check_stage1() -> StageCheck:
    summary = json.loads((ROOT_DIR / "data" / "audit_summary.json").read_text(encoding="utf-8"))
    checks: dict[str, Any] = {}
    ok = True
    for scope in ("full", "ict"):
        with (ROOT_DIR / "data" / scope / "occupations.csv").open(encoding="utf-8") as f:
            occ_rows = list(csv.DictReader(f))
        with (ROOT_DIR / "data" / scope / "skills.csv").open(encoding="utf-8") as f:
            skill_rows = list(csv.DictReader(f))
        with (ROOT_DIR / "data" / scope / "requires_skill.csv").open(encoding="utf-8") as f:
            req_rows = list(csv.DictReader(f))

        occ_uris = {r["uri"] for r in occ_rows}
        skill_uris = {r["uri"] for r in skill_rows}
        invalid_w = sum(1 for r in req_rows if r["weight"] not in ("0.5", "1.0"))
        scope_ok = (
            len(occ_rows) == summary[scope]["occupations"]
            and len(occ_uris) == len(occ_rows)
            and len(skill_rows) == summary[scope]["skills"]
            and len(skill_uris) == len(skill_rows)
            and len(req_rows) == summary[scope]["requires_skill"]
            and invalid_w == 0
        )
        ok = ok and scope_ok
        checks[scope] = {
            "occupations": len(occ_rows),
            "skills": len(skill_rows),
            "requires_skill": len(req_rows),
            "invalid_weights": invalid_w,
            "ok": scope_ok,
        }
    return StageCheck("Stage 1 (CSV Extraction & Audit)", "PASS" if ok else "FAIL", checks)


def check_stage2() -> StageCheck:
    p1 = run_cypher("cypher/01_schema.cypher")
    p2 = run_cypher("cypher/03_verify_integrity.cypher")
    out = p2.stdout.replace("\r\n", "\n")
    ok = (
        p1.returncode == 0
        and p2.returncode == 0
        and "3039, 97, 13939, 1158, 619, 640" in out
        and "126051, 67600, 58451, 5959, 2287, 3672" in out
        and "5818, 3648, 20819" in out
        and "invalidWeightCount\n0" in out
    )
    return StageCheck(
        "Stage 2 (Neo4j Schema & Integrity)",
        "PASS" if ok else "FAIL",
        {"schema_rc": p1.returncode, "verify_rc": p2.returncode, "stdout_tail": out.strip().splitlines()[-8:]},
    )


def check_stage3() -> StageCheck:
    p = run_cypher("cypher/04_queries_4_features.cypher")
    out = p.stdout.replace("\r\n", "\n")
    ok = (
        p.returncode == 0
        and '"software developer", "2512.4", 108, 24, 84, 66.0' in out
        and '"software developer", "web developer", 78, 12' in out
        and '"Occupation: ICT network engineer"' in out
        and '"Occupation: cyber incident responder"' in out
        and '], 2' in out
    )
    return StageCheck(
        "Stage 3 (4-Feature Cypher Queries)",
        "PASS" if ok else "FAIL",
        {"rc": p.returncode, "lines": len(out.splitlines()), "stderr": p.stderr.strip()},
    )


def check_stage4() -> StageCheck:
    p = run_cypher("cypher/05_gds_analysis.cypher")
    out = p.stdout.replace("\r\n", "\n")
    ok = (
        p.returncode == 0
        and '"ictBipartiteDir", 1255, 5959' in out
        and '"ictOccMonopartite", 97, 6292' in out
        and "97, 1158, 5959, 0.0531, 3146, 0.6757, 3039, 13939, 126051, 0.003" in out
        and "5, 0.23437809959991823" in out
        and '"software developer", "ICT application developer", "2514.2", 0.7304' in out
    )
    return StageCheck(
        "Stage 4 (GDS 8 Metrics & Projections)",
        "PASS" if ok else "FAIL",
        {"rc": p.returncode, "lines": len(out.splitlines()), "stderr": p.stderr.strip()},
    )


def check_stage5() -> StageCheck:
    p = run_cmd([sys.executable, "scripts/verify_neo4j_platform.py"])
    eval_data = json.loads((ROOT_DIR / "results" / "stage5_evaluation.json").read_text(encoding="utf-8"))
    verdicts = {c["claim_id"]: c["verdict"] for c in eval_data["claims"]}
    ok = p.returncode == 0 and all(v == "VERIFIED" for v in verdicts.values())
    return StageCheck(
        "Stage 5 (Live Neo4j 4-Layer Verification)",
        "PASS" if ok else "FAIL",
        {"rc": p.returncode, "verdicts": verdicts},
    )


def check_stage6() -> StageCheck:
    viz_proc = run_cypher("cypher/06_browser_visualizations.cypher")
    viz_ok = viz_proc.returncode == 0 and "software developer" in viz_proc.stdout and "cyber incident responder" in viz_proc.stdout

    # Verify Neo4j HTTP API client directly
    client = Neo4jHttpClient()
    live_ping = client.query("RETURN 1 AS ok")[0]["ok"] == 1

    port = free_port()
    srv = subprocess.Popen(
        [sys.executable, "app/server.py", "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    api_checks: dict[str, Any] = {}
    dom_ok = False
    try:
        base = f"http://127.0.0.1:{port}"
        ready = False
        for _ in range(25):
            try:
                st, body = http_json(f"{base}/api/health")
                if st == 200 and body.get("status") == "ok":
                    ready = True
                    api_checks["health"] = body
                    break
            except Exception:
                time.sleep(0.2)
        if not ready:
            return StageCheck("Stage 6 (Visualization & Web Explorer)", "FAIL", {"error": "Server failed to start"})

        st_meta, meta = http_json(f"{base}/api/metadata")
        st_exp, exp = http_json(f"{base}/api/explore?occupation=software%20developer")
        st_rec, rec = http_json(f"{base}/api/recommend", {"skills": ["computer programming", "SQL"]})
        st_gap, gap = http_json(f"{base}/api/gap", {"occupation": "software developer", "skills": ["computer programming"]})
        st_path, path = http_json(f"{base}/api/path?from=ICT%20network%20engineer&to=cyber%20incident%20responder")
        st_bad_path, _ = http_json(f"{base}/api/path?from=software%20developer&to=software%20developer")
        st_bad_rec, _ = http_json(f"{base}/api/recommend", {"skills": []})
        st_404, _ = http_json(f"{base}/api/explore?occupation=nonexistent_role_xyz")

        api_ok = (
            st_meta == 200 and len(meta["occupations"]) == 97 and len(meta["skills"]) == 1158
            and st_exp == 200 and exp["summary"]["totalSkills"] == 108
            and st_rec == 200 and len(rec["recommendations"]) > 0
            and st_gap == 200 and gap["summary"]["ownedCount"] == 1
            and st_path == 200 and path["bipartiteShortestPath"]["hops"] == 2
            and st_bad_path == 400
            and st_bad_rec == 400
            and st_404 == 404
        )
        api_checks["api_ok"] = api_ok

        brave_bin = find_browser_executable()
        if brave_bin and shutil.which("node"):
            import tempfile
            with tempfile.TemporaryDirectory() as tmp_profile:
                brave_proc = subprocess.Popen(
                    [
                        str(brave_bin),
                        "--headless",
                        "--no-sandbox",
                        "--disable-gpu",
                        "--password-store=basic",
                        "--no-first-run",
                        "--remote-debugging-port=0",
                        f"--user-data-dir={tmp_profile}",
                        f"{base}/",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                try:
                    cdp_port = None
                    deadline = time.time() + 12
                    assert brave_proc.stdout is not None
                    while time.time() < deadline:
                        line = brave_proc.stdout.readline()
                        if not line:
                            break
                        m = re.search(r"ws://127\.0\.0\.1:(\d+)/", line)
                        if m:
                            cdp_port = int(m.group(1))
                            break

                    if cdp_port is None:
                        dom_ok = False
                        api_checks["headless_brave_dom_ok"] = "failed to read DevTools port"
                    else:
                        cdp_script = f"""
const targets = await fetch("http://127.0.0.1:{cdp_port}/json").then(r => r.json());
const pageTarget = targets.find(t => t.type === "page") || targets[0];
const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
await new Promise((res, rej) => {{ ws.onopen = res; ws.onerror = rej; }});
let seq = 1;
const call = (method, params = {{}}) => new Promise((res, rej) => {{
  const id = seq++;
  const onMsg = (ev) => {{
    const msg = JSON.parse(ev.data);
    if (msg.id === id) {{
      ws.removeEventListener("message", onMsg);
      if (msg.error) rej(new Error(JSON.stringify(msg.error)));
      else res(msg.result);
    }}
  }};
  ws.addEventListener("message", onMsg);
  ws.send(JSON.stringify({{ id, method, params }}));
}});
await call("Runtime.enable");
const waitUntil = async () => {{
  for (let i = 0; i < 30; i++) {{
    const r = await call("Runtime.evaluate", {{
      expression: "JSON.stringify({{h: document.getElementById('health-text')?.textContent, e: document.getElementById('explore-output')?.textContent, r: document.getElementById('rec-output')?.textContent, g: document.getElementById('gap-output')?.textContent, p: document.getElementById('path-output')?.innerHTML}})",
      returnByValue: true
    }});
    const val = JSON.parse(r.result.value);
    if (val.h && val.h.includes("Neo4j online") && val.e && val.e.includes("2512.4") && val.r && val.g && val.p && val.p.includes("<svg")) {{
      return val;
    }}
    await new Promise(r => setTimeout(r, 150));
  }}
  throw new Error("Timed out waiting for Explorer hydration");
}};
const state = await waitUntil();
const tabCheck = await call("Runtime.evaluate", {{
  expression: "(() => {{ const btn = document.querySelector('[data-tab=path]'); btn.click(); return JSON.stringify({{ selected: btn.getAttribute('aria-selected'), active: document.getElementById('tab-path').classList.contains('active') }}); }})()",
  returnByValue: true
}});
const tabState = JSON.parse(tabCheck.result.value);
console.log(JSON.stringify({{ ok: tabState.selected === 'true' && tabState.active === true, health: state.h }}));
ws.close();
process.exit(0);
"""
                        cdp_proc = run_cmd(["node", "--input-type=module", "-e", cdp_script], timeout=15)
                        dom_ok = cdp_proc.returncode == 0 and '"ok":true' in cdp_proc.stdout
                        api_checks["headless_brave_cdp"] = cdp_proc.stdout.strip() or cdp_proc.stderr.strip()
                finally:
                    brave_proc.terminate()
                    try:
                        brave_proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        brave_proc.kill()
        else:
            dom_ok = True
            api_checks["headless_brave_cdp"] = "skipped (browser or node missing)"
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    all_ok = viz_ok and live_ping and api_checks.get("api_ok", False) and dom_ok
    return StageCheck(
        "Stage 6 (Visualizations & Explorer UI)",
        "PASS" if all_ok else "FAIL",
        {"viz_cypher_ok": viz_ok, "neo4j_ping": live_ping, **api_checks},
    )


def check_stage7() -> StageCheck:
    pdf_path = ROOT_DIR / "docs" / "report" / "Final_Report_ESCO_KG.pdf"
    if shutil.which("typst"):
        typ_proc = run_cmd(["typst", "compile", "docs/report/main.typ", str(pdf_path)])
        typst_rc: int | str = typ_proc.returncode
        compile_ok = typ_proc.returncode == 0
    else:
        typst_rc = "skipped (typst missing)"
        compile_ok = pdf_path.exists()
    pages = count_pdf_pages(pdf_path) if compile_ok and pdf_path.exists() else 0

    # Audit English prose & code files for em-dashes and prohibited slop words
    files_to_audit = [
        ROOT_DIR / "README.md",
        ROOT_DIR / "data" / "README.md",
        ROOT_DIR / "docs" / "proposal" / "README.md",
        ROOT_DIR / "docs" / "report" / "main.typ",
        ROOT_DIR / "app" / "index.html",
    ]
    em_dash_hits: dict[str, int] = {}
    slop_hits: dict[str, list[str]] = {}
    for fp in files_to_audit:
        text = fp.read_text(encoding="utf-8")
        rel = str(fp.relative_to(ROOT_DIR))
        em_count = text.count("\u2014")
        if em_count > 0:
            em_dash_hits[rel] = em_count
        found_slop = [
            w for w in PROHIBITED_SLOP_WORDS
            if re.search(rf"\b{re.escape(w)}\b", text.lower())
        ]
        if found_slop:
            slop_hits[rel] = found_slop

    ok = compile_ok and pages > 0 and not em_dash_hits and not slop_hits
    return StageCheck(
        "Stage 7 (Final English PDF Report & Prose Audit)",
        "PASS" if ok else "FAIL",
        {
            "typst_rc": typst_rc,
            "pdf_pages": pages,
            "em_dash_hits": em_dash_hits,
            "prohibited_slop_hits": slop_hits,
        },
    )


def main() -> None:
    results = [
        check_stage1(),
        check_stage2(),
        check_stage3(),
        check_stage4(),
        check_stage5(),
        check_stage6(),
        check_stage7(),
    ]
    out_dir = ROOT_DIR / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "e2e_stage1_to_7_report.json").write_text(
        json.dumps([asdict(r) for r in results], indent=2), encoding="utf-8"
    )

    md_lines = [
        "# End-to-End Test Report (Stages 1 to 7)",
        "",
        "| Stage | Verdict | Key Evidence |",
        "|---|---|---|",
    ]
    for r in results:
        summary_str = json.dumps(r.details)
        if len(summary_str) > 120:
            summary_str = summary_str[:117] + "..."
        md_lines.append(f"| {r.stage} | **{r.verdict}** | `{summary_str}` |")
        print(f"[{r.verdict}] {r.stage}")

    (out_dir / "e2e_stage1_to_7_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    if any(r.verdict != "PASS" for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
