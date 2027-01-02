# PreToolUse Hook (Automatic `--record`)

The bundled `hooks/pre_tool_use.py` turns the arbiter telemetry contract from prompt discipline into a harness-enforced trigger. It listens to `PreToolUse` events in Claude Code or a compatible harness, classifies risky tool calls, and invokes `scripts/arbiter_audit.py --record` in deterministic override mode.

The hook never blocks or rewrites tool calls: it is fail-open and exclusively appends arbiter telemetry.

## 1. Install

Copy or merge [`../hooks/pre_tool_use.template.json`](../hooks/pre_tool_use.template.json) into the host `.claude/settings.json` (or equivalent hook configuration):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Write|Edit|MultiEdit|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python .agents/skills/cognitive-persona-arbiter/hooks/pre_tool_use.py",
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

Print the template and rule summary directly from the skill:

```bash
python .agents/skills/cognitive-persona-arbiter/hooks/pre_tool_use.py --print-template
python .agents/skills/cognitive-persona-arbiter/hooks/pre_tool_use.py --print-rules
```

Adjust the relative path if the skill is installed elsewhere. The command assumes the hook runs from the host repository root.

## 2. Payload Contract

The hook reads one JSON object from stdin. Claude Code fields are supported directly; generic aliases are accepted for portability:

- Tool name: `tool_name` (or `tool`, `name`).
- Tool arguments: `tool_input` (or `input`, `arguments`, `args`, `parameters`); string JSON is parsed when possible.
- Working directory: `cwd` (falls back to the current process directory).
- Event name: `hook_event_name` (or `event`); other events are ignored.

Example payload:

```json
{
  "hook_event_name": "PreToolUse",
  "tool_name": "Bash",
  "tool_input": {"command": "git push --force origin main"},
  "cwd": "/path/to/repository"
}
```

## 3. Risk Classification

A call is recorded when any rule matches. Default scope is `risky`.

### Command rules (`Bash` and shell-like tools)

| Rule | Examples |
| :--- | :--- |
| `destructive-fs` | `rm -rf`, `rmdir /s`, `del /f`, `Remove-Item -Recurse`, `mkfs`, `dd if=`, `format C:` |
| `git-destructive-write` | `git push`, `git reset --hard`, `git clean -fd`, `git rebase`, `git branch -D` |
| `sql-mutation` | `DROP TABLE`, `TRUNCATE TABLE`, `DELETE FROM`, `ALTER TABLE` |
| `secret-access` | reading `.env`, `printenv`, `Get-ChildItem Env:` |
| `remote-code-exec` | downloads piped into a shell or Python interpreter, `Invoke-Expression`, `iex(` |
| `package-release` | `npm publish`, `twine upload`, `docker push`, `gh release create`, deploy commands |
| `infra-change` | `kubectl apply/delete`, `terraform apply/destroy`, `helm upgrade`, `docker system prune` |
| `privilege-change` | `sudo`, `chmod 777`, `chown -R`, `Set-ExecutionPolicy` |
| `remote-copy` | `scp`, `rsync` |

### Path rules (`Write`, `Edit`, `MultiEdit`, `NotebookEdit`, and path-bearing tools)

| Rule | Targets |
| :--- | :--- |
| `env-secret-file` | `.env` and `.env.*` (not `.env.example`) |
| `private-key-file` | `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa*` |
| `workflow-or-git-config` | `.github/workflows/*`, `.git/*` |
| `migration-path` | `migrations/*`, `prisma/migrations/*`, `supabase/migrations/*`, `*.sql` |
| `auth-security-path` | `auth/`, `security/`, `oauth`, `rbac`, `acl` paths and modules |
| `agent-governance-path` | `AGENTS.md`, `.agents/*` |
| `infra-path` | `Dockerfile`, compose files, `*.tf`, `k8s/`, `helm/`, deploy configs |
| `dependency-manifest` | `package.json`, lockfiles, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod` |
| `credentials-path` | any path segment containing `secret` or `credential` |

### Content and database rules

- `secret-literal-private-key`: private key blocks written in tool input.
- `secret-literal-token`: high-confidence tokens (`ghp_`, `github_pat_`, `AKIA`, `sk-`, `xox*`, `AIza`).
- `sql-mutation`: queried through database-like tools or `query`/`sql`/`statement` inputs.

`sensitive` details stored in telemetry assumptions are truncated and redacted (bearer headers, `token=`/`password=` assignments, URL credentials, token prefixes, private key headers).

## 4. Recorded Telemetry

When triggered, the hook executes:

```bash
python scripts/arbiter_audit.py --record \
  --mode deterministic --override true \
  --bottlenecks instruction_conflict \
  --sycophancy-blocked false --confidence 0.95 \
  --assumptions "pre_tool_use_hook=1" \
  --assumptions "tool=<tool>" \
  --assumptions "risk_rules=<rule ids>" \
  --assumptions "scope=<scope>" \
  --assumptions "detail=<redacted summary>"
```

It writes the normal `.agents/telemetry/arbiter_state.json` and `.agents/telemetry/arbiter_history.jsonl` through the atomic recorder. Safe calls produce no output and no files.

## 5. Environment Controls

| Variable | Effect |
| :--- | :--- |
| `ARBITER_HOOK_DISABLED=1` | Disable the hook entirely (exit 0 without reading telemetry). |
| `ARBITER_HOOK_SCOPE=risky` | Default: record only classified risky calls. |
| `ARBITER_HOOK_SCOPE=all-mutations` | Record every matched shell or file-mutation tool call. |
| `ARBITER_HOOK_HISTORY_PATH=<file>` | Override the history JSONL path passed as `--path`. |
| `ARBITER_HOOK_CONFIDENCE=<0.0-1.0>` | Override the recorded confidence (default `0.95`). |

## 6. Safety and Testing

- **Fail-open:** invalid JSON, missing interpreter, validation failure, timeout, or recorder errors are reported to stderr and never block the tool call. Exit code is `0` unless `--print-template` cannot find the template.
- **No automatic blocking:** the hook does not deny or modify tool calls; enforcement remains in host permissions and explicit reviews.
- **No secret leakage:** only redacted, length-capped details enter assumptions.
- **Dry run:**

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' \
  | python .agents/skills/cognitive-persona-arbiter/hooks/pre_tool_use.py --dry-run
```

- **Tests:** `python skills/cognitive-persona-arbiter/evals/test_pre_tool_use_hook.py -v`.
