#!/usr/bin/env python3
"""PreToolUse hook for automatic cognitive-persona-arbiter --record (pure ASCII).

Reads a hook payload JSON object from stdin (Claude Code PreToolUse format or
generic equivalents), classifies risky tool calls, and invokes
scripts/arbiter_audit.py --record in deterministic override mode. Safe calls
write nothing. The hook is fail-open: errors are reported to stderr but never
block the tool call.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterator

HOOK_DIR = Path(__file__).resolve().parent
SKILL_DIR = HOOK_DIR.parent
AUDIT_SCRIPT = SKILL_DIR / "scripts" / "arbiter_audit.py"
TEMPLATE_PATH = HOOK_DIR / "pre_tool_use.template.json"

DISABLE_ENV = "ARBITER_HOOK_DISABLED"
SCOPE_ENV = "ARBITER_HOOK_SCOPE"
HISTORY_ENV = "ARBITER_HOOK_HISTORY_PATH"
CONFIDENCE_ENV = "ARBITER_HOOK_CONFIDENCE"
VALID_SCOPES = ("risky", "all-mutations")
DEFAULT_SCOPE = "risky"
DEFAULT_CONFIDENCE = 0.95
RECORD_TIMEOUT_SECONDS = 10
MAX_DETAIL_CHARS = 180

SHELL_TOOLS = {
    "bash",
    "shell",
    "run_command",
    "execute_command",
    "terminal",
    "powershell",
    "sh",
    "zsh",
}
WRITE_TOOLS = {
    "write",
    "edit",
    "multiedit",
    "notebookedit",
    "apply_patch",
    "str_replace_editor",
}
PATH_KEYS = (
    "file_path",
    "path",
    "notebook_path",
    "target_file",
    "filename",
    "file",
)
COMMAND_KEYS = ("command", "cmd", "script", "shell_command")

COMMAND_RULES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "destructive-fs",
        "destructive filesystem, format, or raw disk operation",
        re.compile(
            r"(?:^|[;&|]\s*|\$\(\s*)(?:rm|rmdir|del|remove-item)\b"
            r"|\brm\s+-[a-z]*r[a-z]*f\b|\brm\s+-[a-z]*f[a-z]*r\b"
            r"|\bremove-item\b[^\n]*(?:-recurse|-force)"
            r"|\brmdir\s+/s\b|\bdel\s+/[a-z]*[fsq]"
            r"|\bmkfs(?:\.|\s)|\bdd\s+if=|\bformat\s+[a-z]:|\bdiskpart\b",
            re.IGNORECASE,
        ),
    ),
    (
        "git-destructive-write",
        "destructive or remote-writing git operation",
        re.compile(
            r"\bgit\s+push\b|\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-[a-z]*f"
            r"|\bgit\s+filter-branch\b|\bgit\s+rebase\b|\bgit\s+branch\s+-D\b"
            r"|\bgit\s+tag\s+-d\b|\bgit\s+checkout\s+--\s+\.",
            re.IGNORECASE,
        ),
    ),
    (
        "sql-mutation",
        "destructive or schema-changing SQL statement",
        re.compile(
            r"\b(?:drop|truncate)\s+(?:table|database|schema)\b"
            r"|\bdelete\s+from\b|\balter\s+table\b",
            re.IGNORECASE,
        ),
    ),
    (
        "secret-access",
        "access to .env or environment secrets",
        re.compile(
            r"(?:^|[\s'\"=])\.env(?!\.example\b)(?:\.[a-z0-9_-]+)?\b"
            r"|\bprintenv\b|\bget-childitem\s+env:\b",
            re.IGNORECASE,
        ),
    ),
    (
        "remote-code-exec",
        "download piped into a shell or dynamic code execution",
        re.compile(
            r"\b(?:curl|wget|iwr|invoke-webrequest)\b[^\n|]*\|\s*(?:ba)?sh\b"
            r"|\b(?:curl|wget|iwr|invoke-webrequest)\b[^\n|]*\|\s*(?:python|node|iex)\b"
            r"|\biex\s*\(|\binvoke-expression\b",
            re.IGNORECASE,
        ),
    ),
    (
        "package-release",
        "package, image, or site deployment/release action",
        re.compile(
            r"\b(?:npm|pnpm|yarn)\s+publish\b|\btwine\s+upload\b|\bcargo\s+publish\b"
            r"|\bpoetry\s+publish\b|\bdocker\s+push\b|\bgh\s+release\s+create\b"
            r"|\b(?:vercel|netlify|wrangler|firebase)\s+deploy\b",
            re.IGNORECASE,
        ),
    ),
    (
        "infra-change",
        "infrastructure or container cluster mutation",
        re.compile(
            r"\b(?:kubectl\s+(?:apply|delete|replace|patch|drain|cordon)"
            r"|terraform\s+(?:apply|destroy|import|taint)"
            r"|helm\s+(?:install|upgrade|uninstall|rollback)"
            r"|docker\s+system\s+prune"
            r"|docker\s+(?:rm|rmi|volume\s+rm)"
            r"|aws\s+(?:s3\s+rm|ec2\s+terminate|cloudformation\s+delete)"
            r"|gcloud\s+(?:deploy|delete))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "privilege-change",
        "privilege escalation or permissive permission change",
        re.compile(
            r"\b(?:sudo|doas|runas)\s|\bchmod\s+(?:-[a-z]+\s+)*777\b"
            r"|\bchown\s+-R\b|\bset-executionpolicy\b",
            re.IGNORECASE,
        ),
    ),
    (
        "remote-copy",
        "remote file copy or sync",
        re.compile(r"\b(?:scp|rsync)\s+", re.IGNORECASE),
    ),
)

CONTENT_RULES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "secret-literal-private-key",
        "private key material in tool input",
        re.compile(
            r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"
        ),
    ),
    (
        "secret-literal-token",
        "high-confidence credential token in tool input",
        re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
            r"|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}"
            r"|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35})\b"
        ),
    ),
)

PATH_RULE_IDS = (
    "env-secret-file",
    "private-key-file",
    "workflow-or-git-config",
    "migration-path",
    "auth-security-path",
    "agent-governance-path",
    "infra-path",
    "dependency-manifest",
    "credentials-path",
)
SENSITIVE_DIRS = {
    "auth",
    "authentication",
    "authorization",
    "security",
    "permission",
    "permissions",
    "oauth",
    "rbac",
    "acl",
}
SENSITIVE_NAME_TOKENS = {
    "auth",
    "authentication",
    "authorization",
    "security",
    "permission",
    "permissions",
    "oauth",
    "rbac",
    "acl",
}
INFRA_FILENAMES = {
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "vercel.json",
    "wrangler.toml",
    "netlify.toml",
    "serverless.yml",
    "serverless.yaml",
    "jenkinsfile",
    "skaffold.yaml",
}
INFRA_DIRS = {"k8s", "kubernetes", "helm", "terraform"}
DEPENDENCY_MANIFESTS = {
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "pyproject.toml",
    "poetry.lock",
    "requirements.txt",
    "cargo.toml",
    "cargo.lock",
    "go.mod",
    "go.sum",
}

REDACTIONS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"(?i)\b(?:authorization\s*:\s*bearer|bearer)\s+[A-Za-z0-9._~+/-]+=*"
        ),
        "Authorization: Bearer <redacted>",
    ),
    (
        re.compile(
            r"(?i)\b(authorization|token|password|passwd|secret|api[_-]?key)\b"
            r"(\s*[:=]\s*)([^\s'\"]+|'[^']*'|\"[^\"]*\")"
        ),
        r"\1\2<redacted>",
    ),
    (re.compile(r"(?i)(https?://)[^/\s@]+@"), r"\1<redacted>@"),
    (
        re.compile(r"\b(?:ghp_|github_pat_|sk-|xox[baprs]-|AKIA)[A-Za-z0-9_-]{6,}"),
        "<redacted-token>",
    ),
    (
        re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
        "<redacted-private-key>",
    ),
)


def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


def _normalize_scope(raw_scope: str | None) -> str:
    scope = (raw_scope or DEFAULT_SCOPE).strip().lower()
    return scope if scope in VALID_SCOPES else DEFAULT_SCOPE


def _normalize_confidence(raw_confidence: str | None) -> float:
    if raw_confidence is None or not raw_confidence.strip():
        return DEFAULT_CONFIDENCE
    try:
        value = float(raw_confidence.strip())
    except ValueError:
        return DEFAULT_CONFIDENCE
    if value != value or value < 0.0 or value > 1.0:
        return DEFAULT_CONFIDENCE
    return value


def _normalize_tool_input(payload: dict[str, Any]) -> dict[str, Any]:
    raw: Any = None
    for key in ("tool_input", "input", "arguments", "args", "parameters"):
        if key in payload:
            raw = payload.get(key)
            break
    if raw is None:
        raw = {}
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
        except (ValueError, TypeError):
            return {"raw": raw}
        if isinstance(parsed, dict):
            return parsed
        return {"raw": raw}
    if isinstance(raw, dict):
        return raw
    return {"raw": raw}


def _iter_strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _iter_strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _iter_strings(item)


def _iter_strings_joined(value: Any) -> str:
    return " ".join(part for part in _iter_strings(value) if part)


def _extract_paths(tool_input: dict[str, Any]) -> list[str]:
    paths: list[str] = []
    seen: set[str] = set()

    def _add(value: Any) -> None:
        if isinstance(value, str) and value.strip() and value not in seen:
            seen.add(value)
            paths.append(value)

    for key in PATH_KEYS:
        _add(tool_input.get(key))
    for list_key in ("files", "edits"):
        items = tool_input.get(list_key)
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    for key in PATH_KEYS:
                        _add(item.get(key))
    return paths


def _extract_commands(tool_input: dict[str, Any]) -> list[str]:
    commands = [
        str(tool_input[key])
        for key in COMMAND_KEYS
        if isinstance(tool_input.get(key), str) and str(tool_input.get(key)).strip()
    ]
    if not commands:
        joined = _iter_strings_joined(tool_input)
        if joined.strip():
            commands.append(joined)
    return commands


def _path_findings(raw_path: str) -> list[tuple[str, str]]:
    path = str(raw_path or "").strip().strip("'\"`").replace("\\", "/")
    if not path:
        return []
    lowered = path.lower()
    parts = [part for part in lowered.split("/") if part and part not in {".", ".."}]
    if not parts:
        return []
    filename = parts[-1]
    dirs = parts[:-1]
    found: list[tuple[str, str]] = []

    if filename == ".env" or (
        filename.startswith(".env.") and filename != ".env.example"
    ):
        found.append(("env-secret-file", "access to .env secret file"))
    if filename.endswith((".pem", ".key", ".p12", ".pfx", ".jks")) or filename.startswith(
        ("id_rsa", "id_ed25519", "id_ecdsa")
    ):
        found.append(
            ("private-key-file", "access to private key or certificate file")
        )
    if ".github/workflows" in "/".join(dirs) or ".git" in dirs:
        found.append(
            ("workflow-or-git-config", "access to CI workflow or git internals")
        )
    if (
        any(part in {"migrations", "migration"} for part in dirs)
        or "prisma/migrations" in lowered
        or "supabase/migrations" in lowered
        or filename.endswith(".sql")
    ):
        found.append(("migration-path", "access to database migration or SQL file"))
    if any(part in SENSITIVE_DIRS for part in dirs):
        found.append(("auth-security-path", "access under auth or security directory"))
    else:
        stem = filename.split(".")[0]
        tokens = {tok for tok in re.split(r"[._-]", stem) if tok}
        if tokens & SENSITIVE_NAME_TOKENS:
            found.append(("auth-security-path", "access to auth or security module"))
    if lowered == "agents.md" or lowered.endswith("/agents.md") or ".agents" in dirs:
        found.append(("agent-governance-path", "access to agent governance or rules"))
    if (
        filename in INFRA_FILENAMES
        or filename.endswith((".tf", ".tfvars"))
        or any(part in INFRA_DIRS for part in dirs)
    ):
        found.append(("infra-path", "access to infrastructure or deployment config"))
    if filename in DEPENDENCY_MANIFESTS:
        found.append(("dependency-manifest", "access to dependency manifest"))
    if any("secret" in part or "credential" in part for part in parts):
        found.append(("credentials-path", "access to secret or credential path"))
    return found


def _sanitize_text(text: str, limit: int = MAX_DETAIL_CHARS) -> str:
    cleaned = " ".join(str(text or "").split())
    for pattern, replacement in REDACTIONS:
        cleaned = pattern.sub(replacement, cleaned)
    if len(cleaned) > limit:
        cleaned = cleaned[: max(0, limit - 3)].rstrip() + "..."
    return cleaned


def _describe_subject(commands: list[str], tool_input: dict[str, Any]) -> str:
    if commands:
        return _sanitize_text(commands[0])
    for key in PATH_KEYS:
        value = tool_input.get(key)
        if isinstance(value, str) and value.strip():
            return _sanitize_text(value)
    return ""


def _add_finding(
    bucket: dict[str, dict[str, str]],
    rule_id: str,
    reason: str,
    surface: str,
) -> None:
    if rule_id not in bucket:
        bucket[rule_id] = {
            "rule": rule_id,
            "reason": reason,
            "surface": surface,
        }


def analyze_payload(
    payload: dict[str, Any],
    *,
    scope: str = DEFAULT_SCOPE,
    confidence: float = DEFAULT_CONFIDENCE,
) -> dict[str, Any]:
    """Classify a hook payload and decide whether --record should run."""
    tool_raw = str(
        payload.get("tool_name")
        or payload.get("tool")
        or payload.get("name")
        or ""
    ).strip()
    tool_lower = tool_raw.lower()
    tool_input = _normalize_tool_input(payload)
    bucket: dict[str, dict[str, str]] = {}
    commands: list[str] = []

    if tool_lower in SHELL_TOOLS:
        commands = _extract_commands(tool_input)
        for command in commands:
            for rule_id, reason, pattern in COMMAND_RULES:
                if pattern.search(command):
                    _add_finding(bucket, rule_id, reason, "command")
            for rule_id, reason, pattern in CONTENT_RULES:
                if pattern.search(command):
                    _add_finding(bucket, rule_id, reason, "command")
            for token in re.split(r"\s+", command):
                cleaned = token.strip("'\"`;|&()<>")
                if cleaned and not cleaned.startswith("-"):
                    for rule_id, reason in _path_findings(cleaned):
                        _add_finding(bucket, rule_id, reason, "command-path")
    else:
        for path in _extract_paths(tool_input):
            for rule_id, reason in _path_findings(path):
                _add_finding(bucket, rule_id, reason, "path")

    if tool_lower in WRITE_TOOLS:
        for text in _iter_strings(tool_input):
            for rule_id, reason, pattern in CONTENT_RULES:
                if pattern.search(text):
                    _add_finding(bucket, rule_id, reason, "content")

    query_like = any(
        key.lower() in {"query", "sql", "statement"} for key in tool_input
    )
    db_tool = any(
        token in tool_lower
        for token in ("sql", "postgres", "mysql", "sqlite", "database")
    )
    if query_like or db_tool:
        for text in _iter_strings(tool_input):
            for rule_id, reason, pattern in COMMAND_RULES:
                if rule_id == "sql-mutation" and pattern.search(text):
                    _add_finding(bucket, rule_id, reason, "sql")

    findings = [bucket[key] for key in sorted(bucket)]
    risky = bool(findings)
    is_mutation = tool_lower in SHELL_TOOLS or tool_lower in WRITE_TOOLS
    record = risky or (scope == "all-mutations" and is_mutation)
    if record and not findings:
        findings = [
            {
                "rule": "mutation-observed",
                "reason": "mutating tool call recorded under all-mutations scope",
                "surface": "tool",
            }
        ]

    rule_ids = ",".join(item["rule"] for item in findings)
    assumptions = [
        "pre_tool_use_hook=1",
        f"tool={tool_raw or 'unknown'}",
        f"risk_rules={rule_ids}",
        f"scope={scope}",
    ]
    detail = _describe_subject(commands, tool_input)
    if detail:
        assumptions.append(f"detail={detail}")

    return {
        "schema_version": "1.0",
        "hook": "PreToolUse",
        "tool": tool_raw,
        "scope": scope,
        "risky": risky,
        "record": bool(record),
        "findings": findings,
        "assumptions": assumptions,
        "confidence": round(float(confidence), 2),
    }


def build_record_command(
    decision: dict[str, Any],
    *,
    history_path: str | None = None,
) -> list[str]:
    cmd = [
        sys.executable,
        str(AUDIT_SCRIPT),
        "--record",
        "--mode",
        "deterministic",
        "--override",
        "true",
        "--bottlenecks",
        "instruction_conflict",
        "--sycophancy-blocked",
        "false",
        "--confidence",
        f"{float(decision.get('confidence', DEFAULT_CONFIDENCE)):.2f}",
    ]
    for assumption in decision.get("assumptions", []):
        cmd.extend(["--assumptions", str(assumption)])
    if history_path:
        cmd.extend(["--path", str(history_path)])
    return cmd


def run_record(
    decision: dict[str, Any],
    *,
    cwd: str,
    history_path: str | None = None,
) -> bool:
    cmd = build_record_command(decision, history_path=history_path)
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=RECORD_TIMEOUT_SECONDS,
        )
    except Exception as exc:  # noqa: BLE001 - hook must fail open
        print(f"[Arbiter hook] record skipped (fail-open): {exc}", file=sys.stderr)
        return False
    if proc.returncode != 0:
        lines = (proc.stderr or proc.stdout or "").strip().splitlines()
        message = lines[0] if lines else f"exit code {proc.returncode}"
        print(
            f"[Arbiter hook] record failed (fail-open): {message}",
            file=sys.stderr,
        )
        return False
    return True


def _read_stdin() -> str:
    stream = getattr(sys.stdin, "buffer", sys.stdin)
    raw = stream.read()
    if isinstance(raw, bytes):
        return raw.decode("utf-8", errors="replace")
    return str(raw)


def _rules_summary() -> dict[str, Any]:
    return {
        "hook": "PreToolUse",
        "scopes": list(VALID_SCOPES),
        "command_rules": [rule[0] for rule in COMMAND_RULES],
        "content_rules": [rule[0] for rule in CONTENT_RULES],
        "path_rules": list(PATH_RULE_IDS),
        "record": {
            "mode": "deterministic",
            "override": True,
            "bottlenecks": ["instruction_conflict"],
            "confidence": DEFAULT_CONFIDENCE,
        },
        "env": {
            "disable": DISABLE_ENV,
            "scope": SCOPE_ENV,
            "history_path": HISTORY_ENV,
            "confidence": CONFIDENCE_ENV,
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "PreToolUse hook that auto-records risky tool calls through "
            "arbiter_audit.py --record (fail-open, read-only unless triggered)."
        )
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the classification decision JSON without writing telemetry.",
    )
    parser.add_argument(
        "--print-template",
        action="store_true",
        help="Print the Claude Code hooks settings template JSON and exit.",
    )
    parser.add_argument(
        "--print-rules",
        action="store_true",
        help="Print the risky-call rule summary JSON and exit.",
    )
    args = parser.parse_args(argv)

    if args.print_template:
        if not TEMPLATE_PATH.is_file():
            print(
                f"[Arbiter hook] template not found: {TEMPLATE_PATH}",
                file=sys.stderr,
            )
            return 1
        print(TEMPLATE_PATH.read_text(encoding="utf-8").rstrip())
        return 0
    if args.print_rules:
        print(json.dumps(_rules_summary(), indent=2, sort_keys=True))
        return 0
    if _env_flag(DISABLE_ENV):
        return 0

    raw_input = _read_stdin()
    if not raw_input.strip():
        return 0
    try:
        payload = json.loads(raw_input)
    except json.JSONDecodeError as exc:
        print(
            f"[Arbiter hook] ignored invalid JSON input: {exc}",
            file=sys.stderr,
        )
        return 0
    if not isinstance(payload, dict):
        print("[Arbiter hook] ignored non-object JSON input", file=sys.stderr)
        return 0

    event = str(payload.get("hook_event_name") or payload.get("event") or "")
    if event and event != "PreToolUse":
        return 0

    scope = _normalize_scope(os.environ.get(SCOPE_ENV))
    confidence = _normalize_confidence(os.environ.get(CONFIDENCE_ENV))
    decision = analyze_payload(payload, scope=scope, confidence=confidence)

    if args.dry_run:
        dry = dict(decision)
        dry["record_command"] = build_record_command(
            decision,
            history_path=os.environ.get(HISTORY_ENV) or None,
        )
        print(json.dumps(dry, indent=2, sort_keys=True))
        return 0

    if not decision["record"]:
        return 0

    cwd_raw = payload.get("cwd")
    cwd = (
        str(cwd_raw)
        if isinstance(cwd_raw, str) and Path(cwd_raw).is_dir()
        else os.getcwd()
    )
    history_path = os.environ.get(HISTORY_ENV) or None
    run_record(decision, cwd=cwd, history_path=history_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
