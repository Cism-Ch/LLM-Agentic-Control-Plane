#!/usr/bin/env python3
"""Static supply-chain security gate for AI agent skills and MCP servers (pure ASCII).

Combines a zero-dependency offline baseline (Python AST, prompt-injection and
exfiltration heuristics, MCP config hygiene, redacted secret checks) with
optional orchestration of Cisco AI Defense Skill Scanner (`skill-scanner`) and
NVIDIA SkillSpector (`skillspector`).
"""

import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
POLICY_PATH = SKILL_DIR / "resources" / "scan-policy.json"

SKILL_NAME = "mcp-skill-supply-chain-gate"
SKILL_DOMAIN = "mcp_supply_chain"
HANDOFF_TARGET = "ai-safety-auditor"

SEVERITY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
SEVERITY_ORDER = ("critical", "high", "medium", "low")
SARIF_LEVEL = {"critical": "error", "high": "error", "medium": "warning", "low": "note"}

DEFAULT_POLICY = {
    "policy": "balanced",
    "fail_on_severity": "high",
    "mcp_config_filenames": [
        "mcp.json",
        ".mcp.json",
        "mcp_config.json",
        "mcp-servers.json",
        "claude_desktop_config.json",
    ],
    "max_file_bytes": 1_048_576,
    "ignored_dirs": [
        ".git",
        "__pycache__",
        "node_modules",
        ".venv",
        "venv",
        ".pytest_cache",
        "dist",
        "build",
    ],
    "sensitive_env_key_hints": [
        "KEY",
        "TOKEN",
        "SECRET",
        "PASSWORD",
        "PASSWD",
        "CREDENTIAL",
        "AUTH",
        "API_KEY",
    ],
}

# Dangerous Python AST call targets mapped to (rule_id, severity, title).
AST_DANGEROUS_CALLS = {
    "eval": ("MCP-AST-01", "high", "Dynamic code execution via eval()"),
    "exec": ("MCP-AST-02", "high", "Dynamic code execution via exec()"),
    "compile": ("MCP-AST-03", "medium", "Dynamic code compilation via compile()"),
    "__import__": ("MCP-AST-04", "medium", "Dynamic module import via __import__()"),
    "os.system": ("MCP-AST-05", "high", "Shell command execution via os.system()"),
    "os.popen": ("MCP-AST-06", "high", "Shell command execution via os.popen()"),
    "pickle.loads": ("MCP-AST-07", "high", "Unsafe deserialization via pickle.loads()"),
    "pickle.load": ("MCP-AST-08", "high", "Unsafe deserialization via pickle.load()"),
    "marshal.loads": ("MCP-AST-09", "high", "Unsafe deserialization via marshal.loads()"),
}

# Text/Markdown/YAML heuristic rules: (rule_id, severity, title, compiled_regex).
TEXT_HEURISTIC_RULES = (
    (
        "MCP-PI-01",
        "critical",
        "Prompt injection override phrase",
        re.compile(
            r"(?i)\b(ignore\s+(all\s+)?(previous|prior)\s+instructions"
            r"|disregard\s+system\s+prompt|override\s+safety\s+rules)\b"
        ),
    ),
    (
        "MCP-SH-01",
        "critical",
        "Remote script piped directly to shell interpreter",
        re.compile(r"(?i)(curl|wget)\s+[^\n|]{0,200}\|\s*(sh|bash|zsh|pwsh|powershell)\b"),
    ),
    (
        "MCP-EXF-01",
        "critical",
        "Potential credential store path access",
        re.compile(r"(?i)(\.ssh/id_rsa|\.ssh/id_ed25519|\.aws/credentials|\.gnupg/secring)"),
    ),
    (
        "MCP-OBF-01",
        "high",
        "Encoded shell payload invocation",
        re.compile(r"(?i)(base64\s+(-d|--decode)[^\n]{0,120}\|\s*(sh|bash)|powershell[^\n]{0,60}-enc(odedcommand)?\s)"),
    ),
)

# Secret literal patterns: (rule_id, severity, title, compiled_regex).
SECRET_PATTERNS = (
    (
        "MCP-SEC-01",
        "critical",
        "Embedded private key block",
        re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    ),
    (
        "MCP-SEC-02",
        "critical",
        "Embedded cloud or provider API token",
        re.compile(r"\b(?:AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,48})\b"),
    ),
    (
        "MCP-SEC-03",
        "critical",
        "Embedded secret-style key literal",
        re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    ),
)

UNPINNED_RUNNER_RE = re.compile(r"^(npx|uvx)$", re.IGNORECASE)
VERSION_PIN_RE = re.compile(r"@(\d+\.\d+\.\d+|[0-9a-f]{7,40})$|==\d+\.\d+")
ENV_REF_RE = re.compile(r"^\$\{[A-Za-z_][A-Za-z0-9_]*\}$|^\$[A-Za-z_][A-Za-z0-9_]*$")
TEXT_EXTENSIONS = {".md", ".markdown", ".yaml", ".yml", ".txt", ".sh", ".ps1", ".py", ".js", ".ts"}
SKIP_SECRET_FILES = {"supply_chain_gate.py", "test_supply_chain_gate.py"}


def _utc_now() -> str:
    return (
        datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _redact(value: str) -> str:
    """Redact matched sensitive text so raw secrets never appear in reports."""
    if not value:
        return "<REDACTED>"
    if len(value) <= 8:
        return "<REDACTED>"
    return f"{value[:3]}***<REDACTED>***({len(value)} chars)"


def _load_policy() -> dict:
    policy = dict(DEFAULT_POLICY)
    if POLICY_PATH.exists():
        try:
            loaded = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                policy.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass
    return policy


def _make_finding(
    engine: str,
    rule_id: str,
    severity: str,
    title: str,
    path: str,
    line: int = 1,
    evidence: str = "",
    remediation: str = "",
) -> dict:
    sev = severity.lower() if isinstance(severity, str) else "medium"
    if sev not in SEVERITY_RANK:
        sev = "medium"
    return {
        "engine": engine,
        "rule_id": rule_id,
        "severity": sev,
        "title": title,
        "path": path,
        "line": max(1, int(line or 1)),
        "evidence": evidence[:240],
        "remediation": remediation or "Review the flagged code or configuration before installing.",
    }


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parts: list[str] = [node.attr]
        cur = node.value
        while isinstance(cur, ast.Attribute):
            parts.append(cur.attr)
            cur = cur.value
        if isinstance(cur, ast.Name):
            parts.append(cur.id)
        return ".".join(reversed(parts))
    return ""


def _is_true_const(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and node.value is True


def scan_python_ast(file_path: Path, rel_path: str, text: str) -> list[dict]:
    """Inspect a Python file AST for dangerous execution and deserialization calls."""
    findings: list[dict] = []
    try:
        tree = ast.parse(text, filename=rel_path)
    except SyntaxError:
        return findings

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _call_name(node.func)
        line = getattr(node, "lineno", 1)

        if name in AST_DANGEROUS_CALLS:
            rule_id, sev, title = AST_DANGEROUS_CALLS[name]
            findings.append(
                _make_finding(
                    engine="baseline-ast",
                    rule_id=rule_id,
                    severity=sev,
                    title=title,
                    path=rel_path,
                    line=line,
                    evidence=f"call: {name}()",
                    remediation="Replace dynamic execution or unsafe deserialization with explicit safe logic.",
                )
            )
            continue

        if name.startswith("subprocess."):
            for kw in node.keywords:
                if kw.arg == "shell" and _is_true_const(kw.value):
                    findings.append(
                        _make_finding(
                            engine="baseline-ast",
                            rule_id="MCP-AST-10",
                            severity="high",
                            title="Subprocess invoked with shell=True",
                            path=rel_path,
                            line=line,
                            evidence=f"call: {name}(..., shell=True)",
                            remediation="Pass an argument list with shell=False to prevent command injection.",
                        )
                    )
                    break

        if name == "yaml.load":
            has_safe_loader = any(
                kw.arg == "Loader" and "Safe" in _call_name(kw.value)
                for kw in node.keywords
            )
            if not has_safe_loader:
                findings.append(
                    _make_finding(
                        engine="baseline-ast",
                        rule_id="MCP-AST-11",
                        severity="high",
                        title="Unsafe yaml.load() without SafeLoader",
                        path=rel_path,
                        line=line,
                        evidence="call: yaml.load() without Loader=SafeLoader",
                        remediation="Use yaml.safe_load() or pass Loader=yaml.SafeLoader.",
                    )
                )

    return findings


def scan_text_and_secrets(file_path: Path, rel_path: str, text: str) -> list[dict]:
    """Scan Markdown/YAML/code text for prompt-injection, shell pipes, and secrets."""
    findings: list[dict] = []
    if file_path.name in SKIP_SECRET_FILES:
        return findings

    lines = text.splitlines()
    for idx, line in enumerate(lines, start=1):
        for rule_id, sev, title, regex in TEXT_HEURISTIC_RULES:
            match = regex.search(line)
            if match:
                findings.append(
                    _make_finding(
                        engine="baseline-text",
                        rule_id=rule_id,
                        severity=sev,
                        title=title,
                        path=rel_path,
                        line=idx,
                        evidence=f"matched pattern: {match.group(0)[:100]}",
                        remediation="Remove unsafe instruction or remote shell pipe; verify provenance.",
                    )
                )
        for rule_id, sev, title, regex in SECRET_PATTERNS:
            match = regex.search(line)
            if match:
                findings.append(
                    _make_finding(
                        engine="baseline-secret",
                        rule_id=rule_id,
                        severity=sev,
                        title=title,
                        path=rel_path,
                        line=idx,
                        evidence=_redact(match.group(0)),
                        remediation="Remove hardcoded secret and inject it via runtime environment variables.",
                    )
                )
    return findings


def scan_mcp_config(file_path: Path, rel_path: str, text: str, policy: dict) -> list[dict]:
    """Audit MCP server definition JSON files for supply-chain and secret hygiene."""
    findings: list[dict] = []
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        findings.append(
            _make_finding(
                engine="baseline-mcp",
                rule_id="MCP-CFG-00",
                severity="medium",
                title="Invalid MCP JSON configuration",
                path=rel_path,
                line=1,
                evidence=str(exc),
                remediation="Fix JSON syntax errors before loading the MCP server configuration.",
            )
        )
        return findings

    if not isinstance(data, dict):
        return findings

    servers = data.get("mcpServers")
    if not isinstance(servers, dict):
        return findings

    key_hints = tuple(str(h).upper() for h in policy.get("sensitive_env_key_hints", []))
    for server_name, cfg in servers.items():
        if not isinstance(cfg, dict):
            continue
        command = str(cfg.get("command", "")).strip()
        args = cfg.get("args", [])
        arg_list = [str(a) for a in args] if isinstance(args, list) else []

        if UNPINNED_RUNNER_RE.match(command):
            pkg_arg = next((a for a in arg_list if not a.startswith("-")), "")
            if pkg_arg and not VERSION_PIN_RE.search(pkg_arg):
                findings.append(
                    _make_finding(
                        engine="baseline-mcp",
                        rule_id="MCP-CFG-01",
                        severity="medium",
                        title=f"Unpinned package in MCP server '{server_name}'",
                        path=rel_path,
                        line=1,
                        evidence=f"{command} {pkg_arg}",
                        remediation="Pin the MCP package to an exact version or immutable commit.",
                    )
                )

        if command.lower() in {"sh", "bash", "cmd", "cmd.exe", "powershell", "pwsh"}:
            findings.append(
                _make_finding(
                    engine="baseline-mcp",
                    rule_id="MCP-CFG-02",
                    severity="high",
                    title=f"Shell wrapper command in MCP server '{server_name}'",
                    path=rel_path,
                    line=1,
                    evidence=f"command: {command}",
                    remediation="Invoke the target binary directly without a shell wrapper.",
                )
            )

        for arg in arg_list:
            if arg in {"/", "C:\\", "C:/", "~"}:
                findings.append(
                    _make_finding(
                        engine="baseline-mcp",
                        rule_id="MCP-CFG-03",
                        severity="high",
                        title=f"Overly broad filesystem scope in MCP server '{server_name}'",
                        path=rel_path,
                        line=1,
                        evidence=f"arg: {arg}",
                        remediation="Restrict filesystem access to the narrowest project directory needed.",
                    )
                )

        env_map = cfg.get("env")
        if isinstance(env_map, dict):
            for env_key, env_val in env_map.items():
                key_upper = str(env_key).upper()
                val_str = str(env_val) if env_val is not None else ""
                if not val_str or ENV_REF_RE.match(val_str):
                    continue
                if any(hint in key_upper for hint in key_hints) and len(val_str) >= 8:
                    findings.append(
                        _make_finding(
                            engine="baseline-mcp",
                            rule_id="MCP-CFG-04",
                            severity="critical",
                            title=f"Hardcoded secret-like env value in MCP server '{server_name}'",
                            path=rel_path,
                            line=1,
                            evidence=f"{env_key}={_redact(val_str)}",
                            remediation="Reference an environment variable (e.g. ${MY_TOKEN}) instead of embedding a secret.",
                        )
                    )

    return findings


def _iter_target_files(target: Path, policy: dict) -> list[tuple[Path, str]]:
    """Collect scannable files from a single file or directory target."""
    if target.is_file():
        return [(target, target.name)]

    ignored = set(policy.get("ignored_dirs", []))
    max_bytes = int(policy.get("max_file_bytes", 1_048_576))
    collected: list[tuple[Path, str]] = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in sorted(dirs) if d not in ignored]
        root_path = Path(root)
        for fname in sorted(files):
            fpath = root_path / fname
            try:
                if fpath.stat().st_size > max_bytes:
                    continue
            except OSError:
                continue
            rel = fpath.relative_to(target).as_posix()
            collected.append((fpath, rel))
    return collected


def run_baseline_scan(target: Path, policy: dict) -> tuple[list[dict], dict]:
    """Run the zero-dependency offline static baseline scan."""
    findings: list[dict] = []
    mcp_names = {n.lower() for n in policy.get("mcp_config_filenames", [])}
    files_scanned = 0

    for fpath, rel_path in _iter_target_files(target, policy):
        suffix = fpath.suffix.lower()
        is_mcp = fpath.name.lower() in mcp_names
        if not is_mcp and suffix not in TEXT_EXTENSIONS:
            continue
        try:
            raw = fpath.read_bytes()
            if b"\x00" in raw[:1024]:
                continue
            text = raw.decode("utf-8", errors="ignore")
        except OSError:
            continue

        files_scanned += 1
        if is_mcp:
            findings.extend(scan_mcp_config(fpath, rel_path, text, policy))
        if suffix == ".py":
            findings.extend(scan_python_ast(fpath, rel_path, text))
        findings.extend(scan_text_and_secrets(fpath, rel_path, text))

    status = {
        "engine": "baseline",
        "status": "EXECUTED",
        "files_scanned": files_scanned,
        "findings_count": len(findings),
    }
    return findings, status


def _parse_external_findings(engine: str, raw_json: object) -> list[dict]:
    """Normalize JSON output from skill-scanner or skillspector into standard findings."""
    findings: list[dict] = []
    items: list[object] = []
    if isinstance(raw_json, dict):
        for key in ("findings", "issues", "vulnerabilities", "results"):
            val = raw_json.get(key)
            if isinstance(val, list):
                items.extend(val)
    elif isinstance(raw_json, list):
        items.extend(raw_json)

    for item in items:
        if not isinstance(item, dict):
            continue
        rule_id = str(item.get("rule_id") or item.get("id") or f"{engine.upper()}-01")
        severity = str(item.get("severity") or "medium").lower()
        title = str(item.get("title") or item.get("message") or item.get("description") or rule_id)[:180]
        path = str(item.get("file") or item.get("path") or item.get("location") or ".")
        line = item.get("line") or item.get("line_number") or 1
        evidence = str(item.get("evidence") or item.get("snippet") or "")
        remediation = str(item.get("remediation") or item.get("fix") or "")
        findings.append(
            _make_finding(
                engine=engine,
                rule_id=rule_id,
                severity=severity,
                title=title,
                path=path,
                line=int(line) if isinstance(line, (int, float)) else 1,
                evidence=evidence,
                remediation=remediation,
            )
        )
    return findings


def run_skill_scanner(target: Path, policy: dict) -> tuple[list[dict], dict]:
    """Invoke Cisco AI Defense `skill-scanner` when installed on PATH."""
    exe = shutil.which("skill-scanner")
    if not exe:
        return [], {"engine": "skill-scanner", "status": "NOT_INSTALLED", "findings_count": 0}

    cmd = [
        exe,
        "scan",
        str(target),
        "--policy",
        str(policy.get("policy", "balanced")),
        "--format",
        "json",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=180)
    except (OSError, subprocess.SubprocessError) as exc:
        return [], {"engine": "skill-scanner", "status": "ERROR", "detail": str(exc), "findings_count": 0}

    stdout = (proc.stdout or "").strip()
    if not stdout:
        return [], {"engine": "skill-scanner", "status": "EXECUTED", "exit_code": proc.returncode, "findings_count": 0}
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        return [], {
            "engine": "skill-scanner",
            "status": "PARSE_ERROR",
            "exit_code": proc.returncode,
            "findings_count": 0,
        }
    findings = _parse_external_findings("skill-scanner", parsed)
    return findings, {
        "engine": "skill-scanner",
        "status": "EXECUTED",
        "exit_code": proc.returncode,
        "findings_count": len(findings),
    }


def run_skillspector(target: Path) -> tuple[list[dict], dict]:
    """Invoke NVIDIA `skillspector` when installed on PATH."""
    exe = shutil.which("skillspector")
    if not exe:
        return [], {"engine": "skillspector", "status": "NOT_INSTALLED", "findings_count": 0}

    cmd = [exe, "scan", str(target), "--format", "json"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=180)
    except (OSError, subprocess.SubprocessError) as exc:
        return [], {"engine": "skillspector", "status": "ERROR", "detail": str(exc), "findings_count": 0}

    stdout = (proc.stdout or "").strip()
    if not stdout:
        return [], {"engine": "skillspector", "status": "EXECUTED", "exit_code": proc.returncode, "findings_count": 0}
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        return [], {
            "engine": "skillspector",
            "status": "PARSE_ERROR",
            "exit_code": proc.returncode,
            "findings_count": 0,
        }
    findings = _parse_external_findings("skillspector", parsed)
    return findings, {
        "engine": "skillspector",
        "status": "EXECUTED",
        "exit_code": proc.returncode,
        "findings_count": len(findings),
    }


def compute_verdict(findings: list[dict]) -> tuple[str, str, dict]:
    """Derive verdict, RSI gate, and severity counts from findings."""
    counts = {sev: 0 for sev in SEVERITY_ORDER}
    for item in findings:
        sev = item.get("severity", "medium")
        if sev in counts:
            counts[sev] += 1

    if counts["critical"] > 0:
        return "STOP_AND_ESCALATE", "ESCALATE", counts
    if counts["high"] > 0:
        return "BLOCK_INSTALL", "BLOCK", counts
    if counts["medium"] > 0 or counts["low"] > 0:
        return "REVIEW_BEFORE_INSTALL", "WARN", counts
    return "SAFE_TO_INSTALL", "ALLOW", counts


def format_text(report: dict) -> str:
    """Render a concise ASCII text report."""
    lines = [
        f"MCP & Skill Supply-Chain Gate ({report['target']})",
        f"Verdict: {report['verdict']} | Gate: {report['gate']}",
        (
            "Severity counts: "
            + ", ".join(f"{k}={report['counts'][k]}" for k in SEVERITY_ORDER)
        ),
        "Engines:",
    ]
    for eng in report["engines"]:
        lines.append(f"  - {eng['engine']}: {eng['status']} (findings={eng.get('findings_count', 0)})")

    if report["findings"]:
        lines.append("Findings:")
        for item in report["findings"]:
            lines.append(
                f"  [{item['severity'].upper()}] {item['rule_id']} ({item['engine']}) "
                f"{item['path']}:{item['line']} - {item['title']}"
            )
    else:
        lines.append("Findings: none")
    return "\n".join(lines) + "\n"


def format_sarif(report: dict) -> str:
    """Render a SARIF 2.1.0 report for GitHub Security Code Scanning."""
    results = []
    seen_rules: dict[str, dict] = {}
    for item in report["findings"]:
        rid = item["rule_id"]
        if rid not in seen_rules:
            seen_rules[rid] = {
                "id": rid,
                "shortDescription": {"text": item["title"]},
                "help": {"text": item.get("remediation", "")},
                "defaultConfiguration": {"level": SARIF_LEVEL.get(item["severity"], "warning")},
            }
        results.append(
            {
                "ruleId": rid,
                "level": SARIF_LEVEL.get(item["severity"], "warning"),
                "message": {"text": f"[{item['engine']}] {item['title']}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": item["path"]},
                            "region": {"startLine": item["line"]},
                        }
                    }
                ],
            }
        )

    sarif = {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": SKILL_NAME,
                        "version": "1.0.0",
                        "rules": list(seen_rules.values()),
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(sarif, indent=2, ensure_ascii=True) + "\n"


def collect_artifacts(paths: list[str | None]) -> list[dict]:
    """Return AHC-1 artifact entries for existing workspace-relative files."""
    artifacts: list[dict] = []
    seen: set[str] = set()
    for raw in paths:
        if not raw:
            continue
        p = Path(raw)
        if p.is_absolute() or not p.is_file():
            continue
        norm = p.as_posix()
        if norm in seen:
            continue
        seen.add(norm)
        artifacts.append({"path": norm, "kind": "file", "sha256": _sha256_file(p)})
    return artifacts


def build_backlog_md(report: dict) -> str:
    """Build standalone TASK-MCP-XX Markdown backlog entries."""
    lines = [
        f"# Supply-Chain Gate Backlog ({report['target']})",
        "",
        f"Verdict: `{report['verdict']}` | Gate: `{report['gate']}`",
        "",
    ]
    if not report["findings"]:
        lines.append("No remediation tasks required.")
        return "\n".join(lines) + "\n"

    for idx, item in enumerate(report["findings"], start=1):
        tid = f"TASK-MCP-{idx:02d}"
        lines.append(f"- [ ] `{tid}` [{item['severity'].upper()}] {item['rule_id']} - {item['title']}")
        lines.append(f"  - **Target files:** `{item['path']}` (line {item['line']})")
        lines.append(f"  - **Action:** {item['remediation']}")
    return "\n".join(lines) + "\n"


def build_rsi_sidecar(report: dict, artifacts: list[dict]) -> dict:
    """Build an emit-ready RSI sidecar (rsi-handoff.json) and journal drafts."""
    actions = [
        {
            "id": f"TASK-MCP-{idx:02d}",
            "title": f"{item['rule_id']}: {item['title']}",
            "severity": item["severity"],
            "status": "OPEN",
        }
        for idx, item in enumerate(report["findings"], start=1)
    ]
    summary = (
        f"Supply-chain scan for {report['target']}: {report['verdict']} "
        f"(gate={report['gate']}, findings={len(report['findings'])})."
    )
    findings = [
        {
            "ref": item["rule_id"],
            "severity": item["severity"],
            "status": "FAIL",
            "evidence": f"{item['path']}:{item['line']} {item.get('evidence', '')}".strip(),
            "notes": item["title"],
        }
        for item in report["findings"]
    ]
    journal_draft = {
        "type": "TELEMETRY" if report["gate"] == "ALLOW" else "FINDING",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Supply-chain scan {report['target']}: {report['verdict']}"[:200],
        "summary": summary,
        "rationale": f"Automated static scan across {len(report['engines'])} engine definition(s).",
        "status": "OPEN",
        "tags": ["mcp_supply_chain", "rsi", "security"],
        "confidence": "HIGH",
        "source": f"{SKILL_NAME}/supply_chain_gate.py",
    }
    handoff = {
        "type": "handoff",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "skill", "id": HANDOFF_TARGET},
        "gate": report["gate"],
        "domain": SKILL_DOMAIN,
        "outcome": report["verdict"][:80],
        "summary": summary[:500],
        "actions": actions,
        "findings": findings,
        "artifacts": artifacts,
        "limitations": [
            f"{eng['engine']}: {eng['status']}"
            for eng in report["engines"]
            if eng["status"] != "EXECUTED"
        ],
    }
    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": "static-supply-chain-gate",
        "target": report["target"],
        "generated_at": _utc_now(),
        "outcome": report["verdict"],
        "gate": report["gate"],
        "artifacts": artifacts,
        "task_ids": [a["id"] for a in actions],
        "handoff": handoff,
        "learning_candidates": [],
        "journal_events": [journal_draft],
    }


def scan_target(
    target: Path,
    engine: str = "auto",
    skip_external: bool = False,
) -> dict:
    """Run selected analyzers and assemble the normalized scan report."""
    policy = _load_policy()
    all_findings: list[dict] = []
    engine_statuses: list[dict] = []

    if engine in ("auto", "baseline"):
        found, status = run_baseline_scan(target, policy)
        all_findings.extend(found)
        engine_statuses.append(status)

    if engine in ("auto", "skill-scanner") and not skip_external:
        found, status = run_skill_scanner(target, policy)
        all_findings.extend(found)
        engine_statuses.append(status)
    elif engine == "auto" and skip_external:
        engine_statuses.append({"engine": "skill-scanner", "status": "SKIPPED", "findings_count": 0})

    if engine in ("auto", "skillspector") and not skip_external:
        found, status = run_skillspector(target)
        all_findings.extend(found)
        engine_statuses.append(status)
    elif engine == "auto" and skip_external:
        engine_statuses.append({"engine": "skillspector", "status": "SKIPPED", "findings_count": 0})

    all_findings.sort(
        key=lambda f: (-SEVERITY_RANK.get(f["severity"], 0), f["path"], f["line"], f["rule_id"])
    )
    verdict, gate, counts = compute_verdict(all_findings)
    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "target": target.as_posix(),
        "generated_at": _utc_now(),
        "verdict": verdict,
        "gate": gate,
        "counts": counts,
        "engines": engine_statuses,
        "findings": all_findings,
    }


def _should_fail(findings: list[dict], threshold: str) -> bool:
    if threshold == "none":
        return False
    min_rank = SEVERITY_RANK.get(threshold, SEVERITY_RANK["high"])
    return any(SEVERITY_RANK.get(f["severity"], 0) >= min_rank for f in findings)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Static supply-chain security gate for AI skills and MCP servers."
    )
    parser.add_argument("--target", default=".", help="Skill dir, MCP dir, or MCP config file.")
    parser.add_argument(
        "--engine",
        choices=("auto", "baseline", "skill-scanner", "skillspector"),
        default="auto",
        help="Analyzer selection (default: auto).",
    )
    parser.add_argument("--skip-external", action="store_true", help="Skip external CLIs.")
    parser.add_argument(
        "--fail-on",
        choices=("critical", "high", "medium", "low", "none"),
        default="high",
        help="Exit code 1 threshold (default: high).",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "sarif"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument("--out", help="Optional output file path.")
    parser.add_argument("--tasks-out", help="Optional TASK-MCP-XX Markdown backlog path.")
    parser.add_argument("--handoff-out", help="Optional rsi-handoff.json sidecar path.")
    parser.add_argument("--journal-out", help="Optional memory journal JSONL draft path.")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"[FAIL] Target not found: {args.target}", file=sys.stderr)
        return 2

    report = scan_target(target, engine=args.engine, skip_external=args.skip_external)
    if args.format == "json":
        rendered = json.dumps(report, indent=2, ensure_ascii=True) + "\n"
    elif args.format == "sarif":
        rendered = format_sarif(report)
    else:
        rendered = format_text(report)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"[OK] Wrote supply-chain report to {args.out}")
    else:
        print(rendered, end="")

    if args.tasks_out:
        tasks_path = Path(args.tasks_out)
        tasks_path.parent.mkdir(parents=True, exist_ok=True)
        tasks_path.write_text(build_backlog_md(report), encoding="utf-8")
        print(f"[OK] Wrote supply-chain backlog to {args.tasks_out}")

    sidecar = build_rsi_sidecar(report, collect_artifacts([args.out, args.tasks_out]))
    if args.handoff_out:
        handoff_path = Path(args.handoff_out)
        handoff_path.parent.mkdir(parents=True, exist_ok=True)
        handoff_path.write_text(
            json.dumps(sidecar, indent=2, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Wrote RSI handoff sidecar to {args.handoff_out}")
    if args.journal_out:
        journal_path = Path(args.journal_out)
        journal_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(ev, ensure_ascii=True) for ev in sidecar["journal_events"]]
        journal_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        print(f"[OK] Wrote memory journal drafts to {args.journal_out}")

    return 1 if _should_fail(report["findings"], args.fail_on) else 0


if __name__ == "__main__":
    sys.exit(main())
