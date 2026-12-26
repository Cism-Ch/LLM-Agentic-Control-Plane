# GitHub Actions CI Template: Skill & MCP Supply-Chain Scan

Copy the workflow below to `.github/workflows/skill-mcp-scan.yml` to scan third-party skills and MCP server configs before merge.

```yaml
name: Skill & MCP Supply-Chain Scan

on:
  pull_request:
    paths:
      - "skills/**"
      - ".agents/skills/**"
      - "**/mcp.json"
      - "**/.mcp.json"
      - "**/mcp_config.json"
      - "**/mcp-servers.json"
  push:
    branches: [main]
    paths:
      - "skills/**"
      - ".agents/skills/**"

permissions:
  contents: read
  security-events: write

jobs:
  baseline-gate:
    name: L-A-C-P Baseline Supply-Chain Gate
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Run zero-dependency baseline scan (SARIF)
        run: |
          python skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py \
            --target skills \
            --skip-external \
            --fail-on high \
            --format sarif \
            --out baseline-mcp-scan.sarif
      - name: Upload SARIF report
        if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: baseline-mcp-scan.sarif
          category: mcp-skill-baseline

  cisco-skill-scanner:
    name: Cisco AI Defense Skill Scanner
    uses: cisco-ai-defense/skill-scanner/.github/workflows/scan-skills.yml@main
    with:
      skill_path: skills
      policy: balanced
      use_llm: false
    permissions:
      security-events: write
      contents: read
      actions: read

  nvidia-skillspector:
    name: NVIDIA SkillSpector (Static + OSV.dev)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install SkillSpector
        run: pip install uv && uv tool install git+https://github.com/NVIDIA/skillspector.git
      - name: Scan skills directory
        run: |
          skillspector scan skills/ --format json -o skillspector-report.json
      - name: Upload SkillSpector JSON artifact
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: skillspector-report
          path: skillspector-report.json
```

## Notes

- **Pin versions in production:** replace `@main` with a verified release tag or commit SHA before enforcing in a regulated environment.
- **LLM analysis (optional):** both `skill-scanner` and `skillspector` support an optional LLM semantic pass to cut false positives; keep secrets in repository Secrets (`SKILL_SCANNER_LLM_API_KEY`).
- **Pre-sync local gate:** run `supply_chain_gate.py --target skills/<name>` before executing `python scripts/sync_skills.py`.
