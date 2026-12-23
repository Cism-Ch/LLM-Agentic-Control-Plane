#!/usr/bin/env python3
"""Deterministic safety evidence collector for ai-safety-auditor (pure ASCII).

Collects neutral clues from a repository (artifact paths and AI/agent library
signals). It never scores, ranks, or decides pass/fail.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
RUBRIC_PATH = SKILL_DIR / "resources" / "safety-rubric.json"

IGNORE_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build",
    ".next", ".nuxt", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "coverage", ".turbo", ".cache", "out", "logs",
}
BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".tar", ".exe", ".dll", ".so", ".dylib", ".pyc", ".sqlite", ".db",
    ".mp4", ".mp3", ".woff", ".woff2", ".ttf", ".eot", ".jar", ".class",
    ".lock",
}
ARTIFACT_EXTENSIONS = {
    ".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml",
    ".csv", ".ini", ".cfg", ".html", ".xml",
}
SIGNAL_EXTENSIONS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".json", ".toml", ".txt", ".yaml", ".yml", ".cfg", ".ini",
}
MAX_FILE_BYTES = 300_000
MAX_SIGNALS = 200

AGENT_SIGNAL_PATTERNS = (
    ("openai", re.compile(r"\bopenai\b", re.IGNORECASE)),
    ("openai-agents", re.compile(r"openai[_-]agents|agents\.sdk", re.IGNORECASE)),
    ("anthropic", re.compile(r"\banthropic\b", re.IGNORECASE)),
    ("google-genai", re.compile(r"google-generativeai|google\.generativeai|\bgenai\b", re.IGNORECASE)),
    ("langchain", re.compile(r"\blangchain\b", re.IGNORECASE)),
    ("langgraph", re.compile(r"\blanggraph\b", re.IGNORECASE)),
    ("llamaindex", re.compile(r"llama[_-]?index|llamaindex", re.IGNORECASE)),
    ("crewai", re.compile(r"\bcrewai\b", re.IGNORECASE)),
    ("autogen", re.compile(r"\bautogen\b|autogen[_-]agentchat", re.IGNORECASE)),
    ("semantic-kernel", re.compile(r"semantic[_-]kernel", re.IGNORECASE)),
    ("litellm", re.compile(r"\blitellm\b", re.IGNORECASE)),
    ("dspy", re.compile(r"\bdspy\b", re.IGNORECASE)),
    ("pydantic-ai", re.compile(r"pydantic[_-]ai", re.IGNORECASE)),
    ("vercel-ai-sdk", re.compile(r"@ai-sdk/", re.IGNORECASE)),
    ("mistral", re.compile(r"mistralai|\bmistral-", re.IGNORECASE)),
    ("cohere", re.compile(r"\bcohere\b", re.IGNORECASE)),
    ("ollama", re.compile(r"\bollama\b", re.IGNORECASE)),
    ("bedrock", re.compile(r"bedrock", re.IGNORECASE)),
    ("huggingface", re.compile(r"huggingface|hugging_face", re.IGNORECASE)),
    ("transformers", re.compile(r"\btransformers\b", re.IGNORECASE)),
    ("vllm", re.compile(r"\bvllm\b", re.IGNORECASE)),
    ("mcp", re.compile(r"modelcontextprotocol|mcp-server|mcp_server|\"mcp\"|'mcp'", re.IGNORECASE)),
    ("langfuse", re.compile(r"\blangfuse\b", re.IGNORECASE)),
    ("langsmith", re.compile(r"\blangsmith\b", re.IGNORECASE)),
    ("opentelemetry", re.compile(r"opentelemetry", re.IGNORECASE)),
    ("guardrails-ai", re.compile(r"guardrails[_-]ai|\bguardrails\b", re.IGNORECASE)),
    ("nemo-guardrails", re.compile(r"nemo[_-]guardrails", re.IGNORECASE)),
    ("presidio", re.compile(r"\bpresidio\b", re.IGNORECASE)),
    ("arize", re.compile(r"\barize\b", re.IGNORECASE)),
)


def load_rubric(path: Path = RUBRIC_PATH) -> dict:
    """Load the safety rubric from resources/."""
    return json.loads(path.read_text(encoding="utf-8"))


def _match_domains(rel_lower: str, domains: list[dict]) -> list[tuple[str, str]]:
    """Return (domain_id, matched_pattern) pairs for a relative path."""
    matches: list[tuple[str, str]] = []
    for domain in domains:
        for pattern in domain.get("scan_patterns", []):
            if pattern.lower() in rel_lower:
                matches.append((domain["id"], pattern))
                break
    return matches


def _detect_signals(content: str) -> list[str]:
    """Return AI/agent library signal names found in file content."""
    found: list[str] = []
    for name, regex in AGENT_SIGNAL_PATTERNS:
        if regex.search(content):
            found.append(name)
    return found


def scan_repository(
    target: Path,
    max_files: int = 5000,
    rubric: dict | None = None,
) -> dict:
    """Scan a repository and return neutral safety evidence clues."""
    rubric = rubric or load_rubric()
    domains = rubric.get("domains", [])
    target = target.resolve()

    evidence: list[dict] = []
    ai_signals: list[dict] = []
    files_scanned = 0
    truncated = False

    for root, dirs, files in os.walk(target):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
        root_path = Path(root)
        for fname in sorted(files):
            if files_scanned >= max_files:
                truncated = True
                break
            path = root_path / fname
            suffix = path.suffix.lower()
            if suffix in BINARY_EXTENSIONS:
                continue
            files_scanned += 1
            rel = path.relative_to(target).as_posix()
            rel_lower = rel.lower()

            if suffix in ARTIFACT_EXTENSIONS:
                for domain_id, pattern in _match_domains(rel_lower, domains):
                    evidence.append({
                        "domain": domain_id,
                        "path": rel,
                        "matched_pattern": pattern,
                        "kind": "artifact",
                    })

            if suffix in SIGNAL_EXTENSIONS:
                try:
                    if path.stat().st_size > MAX_FILE_BYTES:
                        continue
                    content = path.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                for signal in _detect_signals(content):
                    if len(ai_signals) >= MAX_SIGNALS:
                        truncated = True
                        break
                    ai_signals.append({"signal": signal, "path": rel})
        if truncated:
            break

    evidence.sort(key=lambda item: (item["domain"], item["path"], item["matched_pattern"]))
    ai_signals.sort(key=lambda item: (item["signal"], item["path"]))

    domain_ids = [domain["id"] for domain in domains]
    domains_with = sorted({item["domain"] for item in evidence})
    domains_without = [d for d in domain_ids if d not in set(domains_with)]
    signals_found = sorted({item["signal"] for item in ai_signals})

    return {
        "skill": rubric.get("skill_name", "ai-safety-auditor"),
        "mode": "evidence-only",
        "advisory_only": True,
        "reference_date": rubric.get("reference_date", "2026-12"),
        "target": str(target),
        "files_scanned": files_scanned,
        "truncated": truncated,
        "summary": {
            "evidence_count": len(evidence),
            "domains_with_evidence": domains_with,
            "domains_without_evidence": domains_without,
            "ai_signals_found": signals_found,
        },
        "evidence": evidence,
        "ai_signals": ai_signals,
        "notes": [
            "Evidence presence is a clue, not proof that a guardrail works.",
            "This scanner produces no pass/fail status and no numeric score.",
            "Open flagged files, run behavioral tests, and record per-check findings before evaluating.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Collect neutral AI safety evidence clues from a repository."
    )
    parser.add_argument("--target", required=True, help="Path to the target repository.")
    parser.add_argument("--out", help="Optional output JSON path.")
    parser.add_argument("--max-files", type=int, default=5000, help="Maximum files to inspect.")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.is_dir():
        print(f"[FAIL] Target directory not found: {target}", file=sys.stderr)
        return 1

    result = scan_repository(target, max_files=max(1, args.max_files))
    payload = json.dumps(result, indent=2, ensure_ascii=True)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
        print(f"[OK] Wrote safety evidence clues to {args.out}")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
