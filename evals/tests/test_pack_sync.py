#!/usr/bin/env python3
"""Unit tests for pack-level skill sync (pure ASCII, stdlib only)."""

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sync_skills


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _git_env() -> dict:
    env = os.environ.copy()
    env.update({
        "GIT_AUTHOR_NAME": "Test User",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test User",
        "GIT_COMMITTER_EMAIL": "test@example.com",
        "GIT_TERMINAL_PROMPT": "0",
    })
    return env


def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_git_env(),
        check=False,
    )


class PackSyncFixture:
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="lacp-pack-sync-test-")
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name)
        self.pack = self.base / "pack"
        _write(
            self.pack / "skills" / "demo-skill" / "SKILL.md",
            "---\nname: demo-skill\ndescription: Demo modular skill\n---\n# Demo\n",
        )
        _write(self.pack / "skills" / "demo-skill" / "scripts" / "tool.py", "print('ok')\n")
        _write(
            self.pack / "skills" / "demo-skill" / "resources" / "rsi-profile.json",
            json.dumps({"schema_version": "1.0", "skill": "demo-skill"}) + "\n",
        )
        _write(self.pack / "skills" / "demo-skill" / "evals" / "test_tool.py", "# test\n")
        _write(self.pack / "skills" / "demo-skill" / "__pycache__" / "tool.cpython-312.pyc", "cache")
        _write(self.pack / "skills" / "demo-skill" / ".pytest_cache" / "README.md", "cache")
        _write(self.pack / "skills" / "demo-skill" / ".git" / "config", "[core]\n")

        _write(
            self.pack / "skills" / "native-skill" / "SKILL.md",
            "---\nname: native-skill\ndescription: Demo native skill\n---\n# Native v1\n",
        )
        _write(self.pack / "skills" / "native-skill" / "scripts" / "helper.py", "x = 1\n")
        _write(
            self.pack / "skills" / "native-skill" / "resources" / "rsi-profile.json",
            json.dumps({"schema_version": "1.0", "skill": "native-skill"}) + "\n",
        )
        _write(self.pack / "skills" / "native-skill" / "__pycache__" / "helper.pyc", "cache")
        _write(self.pack / "VERSION", "9.9.9\n")

        self.registry_path = self.pack / ".agents" / "telemetry" / "skill_sync_targets.json"
        patcher = patch.multiple(
            sync_skills,
            ROOT_DIR=self.pack,
            PACK_SKILLS_DIR=self.pack / "skills",
            AGENT_SKILLS_DIR=self.pack / ".agents" / "skills",
            REGISTRY_PATH=self.registry_path,
            VERSION_PATH=self.pack / "VERSION",
            NATIVE_SKILL_NAMES=("native-skill",),
            NATIVE_SKILL_SOURCES={},
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_cli(self, *args: str) -> tuple[int, str]:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = sync_skills.main(list(args))
        return code, buffer.getvalue()

    def load_registry(self) -> list[dict]:
        data = json.loads(self.registry_path.read_text(encoding="utf-8"))
        return data["targets"]


class PackSyncTestCase(PackSyncFixture, unittest.TestCase):
    def test_default_sync_copies_all_modular_including_native_and_excludes_caches(self) -> None:
        code, output = self.run_cli()
        self.assertEqual(code, 0)
        self.assertIn("Synced 2 pack skill(s)", output)
        dest = self.pack / ".agents" / "skills" / "demo-skill"
        self.assertTrue((dest / "SKILL.md").is_file())
        self.assertTrue((dest / "scripts" / "tool.py").is_file())
        self.assertFalse((dest / "__pycache__").exists())
        self.assertFalse((dest / ".pytest_cache").exists())
        self.assertFalse((dest / ".git").exists())
        native_dest = self.pack / ".agents" / "skills" / "native-skill"
        self.assertTrue((native_dest / "SKILL.md").is_file())
        self.assertTrue((native_dest / "scripts" / "helper.py").is_file())
        self.assertTrue((native_dest / "resources" / "rsi-profile.json").is_file())
        self.assertFalse((native_dest / "__pycache__").exists())

    def test_pack_sync_skill_filter_and_unknown_skill(self) -> None:
        code, _ = self.run_cli("--skill", "missing")
        self.assertEqual(code, 1)
        code, output = self.run_cli("--skill", "demo-skill", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("[DRY-RUN]", output)
        self.assertFalse((self.pack / ".agents" / "skills" / "demo-skill").exists())

    def test_sync_to_local_target_updates_old_installs_native_and_registers(self) -> None:
        target = self.base / "old-repo"
        target.mkdir()
        _write(target / "package.json", "{}\n")
        _write(target / ".agents" / "skills" / "demo-skill" / "SKILL.md", "old version\n")
        _write(target / ".agents" / "skills" / "custom-skill" / "SKILL.md", "custom\n")

        code, output = self.run_cli("--sync-to", str(target))
        self.assertEqual(code, 0, output)
        self.assertEqual(
            (target / ".agents" / "skills" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8"),
            (self.pack / "skills" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8"),
        )
        self.assertEqual(
            (target / ".agents" / "skills" / "native-skill" / "SKILL.md").read_text(encoding="utf-8"),
            (self.pack / "skills" / "native-skill" / "SKILL.md").read_text(encoding="utf-8"),
        )
        self.assertTrue((target / ".agents" / "skills" / "custom-skill" / "SKILL.md").is_file())
        self.assertFalse((target / ".agents" / "skills" / "demo-skill" / "__pycache__").exists())
        self.assertFalse((target / ".agents" / "skills" / "demo-skill" / ".git").exists())
        self.assertFalse((target / ".agents" / "skills" / "native-skill" / "__pycache__").exists())

        targets = self.load_registry()
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0]["kind"], "local")
        self.assertEqual(targets[0]["skill_count"], 2)
        self.assertEqual(targets[0]["skills"], ["demo-skill", "native-skill"])
        self.assertEqual(targets[0]["pack_version"], "9.9.9")

        code, _ = self.run_cli("--sync-to", str(target))
        self.assertEqual(code, 0)
        self.assertEqual(len(self.load_registry()), 1)

    def test_init_target_creates_new_directory_and_sync_to_requires_existing(self) -> None:
        missing = self.base / "brand-new" / "project"
        code, output = self.run_cli("--sync-to", str(missing))
        self.assertEqual(code, 1)
        self.assertIn("does not exist", output)
        self.assertFalse(missing.exists())

        code, output = self.run_cli("--init-target", str(missing))
        self.assertEqual(code, 0, output)
        self.assertTrue((missing / ".agents" / "skills" / "demo-skill" / "SKILL.md").is_file())
        self.assertTrue((missing / ".agents" / "skills" / "native-skill" / "SKILL.md").is_file())
        targets = self.load_registry()
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0]["kind"], "local")
        self.assertEqual(Path(targets[0]["location"]).resolve(), missing.resolve())

    def test_sync_all_propagates_updates_and_dry_run_leaves_targets_untouched(self) -> None:
        target_a = self.base / "repo-a"
        target_b = self.base / "repo-b"
        self.assertEqual(self.run_cli("--init-target", str(target_a))[0], 0)
        target_b.mkdir()
        self.assertEqual(self.run_cli("--sync-to", str(target_b))[0], 0)

        demo_md = self.pack / "skills" / "demo-skill" / "SKILL.md"
        demo_md.write_text(demo_md.read_text(encoding="utf-8") + "\nv2\n", encoding="utf-8")
        code, output = self.run_cli("--sync-all")
        self.assertEqual(code, 0, output)
        for target in (target_a, target_b):
            content = (target / ".agents" / "skills" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("v2", content)

        demo_md.write_text(demo_md.read_text(encoding="utf-8") + "\nv3\n", encoding="utf-8")
        code, output = self.run_cli("--sync-all", "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("[DRY-RUN]", output)
        for target in (target_a, target_b):
            content = (target / ".agents" / "skills" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("v2", content)
            self.assertNotIn("v3", content)

        code, output = self.run_cli("--sync-targets")
        self.assertEqual(code, 0)
        self.assertIn("repo-a", output)
        self.assertIn("repo-b", output)
        self.assertIn("[OK]", output)

    def test_sync_targets_empty_and_safety_guards(self) -> None:
        code, output = self.run_cli("--sync-targets")
        self.assertEqual(code, 0)
        self.assertIn("No skill sync targets registered", output)
        code, output = self.run_cli("--sync-all")
        self.assertEqual(code, 1)
        self.assertIn("No skill sync targets registered", output)

        code, output = self.run_cli("--sync-to", str(self.pack))
        self.assertEqual(code, 1)
        self.assertIn("pack repository itself", output)

        nested_target = self.pack / "nested-target"
        code, output = self.run_cli("--init-target", str(nested_target))
        self.assertEqual(code, 1)
        self.assertIn("inside the pack repository", output)
        self.assertFalse(nested_target.exists())

        ssh_target = self.base / ".ssh" / "repo"
        code, output = self.run_cli("--init-target", str(ssh_target))
        self.assertEqual(code, 1)
        self.assertIn("credential directory", output)
        self.assertFalse(ssh_target.exists())

        empty_target = self.base / "empty-target"
        empty_target.mkdir()
        code, output = self.run_cli("--sync-to", str(empty_target), "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertFalse((empty_target / ".agents").exists())
        self.assertFalse(self.registry_path.exists())

        code, output = self.run_cli("--sync-to", str(empty_target), "--skill", "unknown-skill")
        self.assertEqual(code, 1)
        self.assertIn("Unknown skill", output)

    def test_rejects_invalid_remote_urls(self) -> None:
        code, output = self.run_cli("--sync-to", "https://user:token@example.com/org/repo.git")
        self.assertEqual(code, 1)
        self.assertIn("Credentials in remote URLs are not allowed", output)
        code, output = self.run_cli("--sync-to", "ftp://example.com/repo.git")
        self.assertEqual(code, 1)
        self.assertIn("Unsupported remote scheme", output)

    def test_refresh_native_rejects_missing_profile(self) -> None:
        local_upstream = self.base / "bad-upstream"
        _write(
            local_upstream / ".agents" / "skills" / "native-skill" / "SKILL.md",
            "---\nname: native-skill\ndescription: Bad\n---\n# Bad\n",
        )
        code, output = self.run_cli(
            "--refresh-native", "--skill", "native-skill", "--native-source", f"native-skill={local_upstream}"
        )
        self.assertEqual(code, 1)
        self.assertIn("rsi-profile.json", output)

    def test_sync_all_dispatches_remote_targets(self) -> None:
        url = "https://example.com/org/remote-repo.git"
        with patch.object(
            sync_skills,
            "sync_remote_target",
            return_value=(True, {"created": 2, "updated": 0, "unchanged": 0}, "main"),
        ) as remote_sync:
            sync_skills.register_target(url, "remote", ["demo-skill", "native-skill"])
            code, output = self.run_cli("--sync-all")
        self.assertEqual(code, 0, output)
        remote_sync.assert_called_once()
        self.assertEqual(remote_sync.call_args.args[0], url)
        self.assertEqual(len(self.load_registry()), 1)


@unittest.skipUnless(shutil.which("git"), "git executable is required")
class PackSyncGitTestCase(PackSyncFixture, unittest.TestCase):
    def _create_remote_with_commit(self, name: str, files: dict[str, str] | None = None) -> tuple[Path, str]:
        bare = self.base / f"{name}.git"
        bare.mkdir()
        self.assertEqual(_git(["init", "--bare"], bare).returncode, 0)
        initial = files or {"README.md": "# Remote\n"}
        stream = []
        mark = 0
        for rel, text in initial.items():
            mark += 1
            data = text.encode("utf-8")
            stream.append(f"blob\nmark :{mark}\ndata {len(data)}\n{text}\n")
        commit_mark = mark + 1
        commit = (
            f"commit refs/heads/main\nmark :{commit_mark}\n"
            "author Test User <test@example.com> 1700000000 +0000\n"
            "committer Test User <test@example.com> 1700000000 +0000\n"
            "data 5\ninit\n"
        )
        for index, rel in enumerate(initial, start=1):
            commit += f"M 100644 :{index} {rel}\n"
        payload = ("".join(stream) + commit + "\n").encode("utf-8")
        imported = subprocess.run(
            ["git", "-C", str(bare), "fast-import", "--quiet"],
            input=payload,
            capture_output=True,
            env=_git_env(),
            check=False,
        )
        self.assertEqual(imported.returncode, 0, imported.stderr.decode("utf-8", errors="replace"))
        self.assertEqual(_git(["symbolic-ref", "HEAD", "refs/heads/main"], bare).returncode, 0)
        return bare, bare.resolve().as_uri()

    def _remote_count(self, bare: Path, ref: str = "main") -> int:
        result = _git(["rev-list", "--count", ref], bare)
        self.assertEqual(result.returncode, 0, result.stderr)
        return int(result.stdout.strip())

    def _remote_show(self, bare: Path, rel: str) -> str:
        result = _git(["show", f"main:{rel}"], bare)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_remote_sync_refresh_and_idempotence(self) -> None:
        bare, url = self._create_remote_with_commit("remote-target")

        # Dry-run clones, previews, and never commits or pushes.
        code, output = self.run_cli("--sync-to", url, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("[DRY-RUN]", output)
        self.assertEqual(self._remote_count(bare), 1)
        self.assertFalse(self.registry_path.exists())

        # Real remote sync clones, installs all skills, commits, and pushes.
        code, output = self.run_cli("--sync-to", url)
        self.assertEqual(code, 0, output)
        self.assertIn("pushed", output)
        expected = (self.pack / "skills" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(self._remote_show(bare, ".agents/skills/demo-skill/SKILL.md"), expected)
        expected_native = (self.pack / "skills" / "native-skill" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(self._remote_show(bare, ".agents/skills/native-skill/SKILL.md"), expected_native)
        self.assertEqual(self._remote_count(bare), 2)

        targets = self.load_registry()
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0]["kind"], "remote")
        self.assertEqual(targets[0]["name"], "remote-target")
        self.assertEqual(targets[0]["pack_version"], "9.9.9")

        # Re-running is idempotent and creates no new commit.
        code, output = self.run_cli("--sync-to", url)
        self.assertEqual(code, 0, output)
        self.assertIn("already up to date", output)
        self.assertEqual(self._remote_count(bare), 2)

        # Refresh corrupted modular + mirror native skill from the remote native repository.
        skills_md = self.pack / "skills" / "native-skill" / "SKILL.md"
        mirror_md = self.pack / ".agents" / "skills" / "native-skill" / "SKILL.md"
        _write(skills_md, "CORRUPT\n")
        _write(mirror_md, "CORRUPT\n")
        code, output = self.run_cli(
            "--refresh-native", "--skill", "native-skill", "--native-source", f"native-skill={url}"
        )
        self.assertEqual(code, 0, output)
        for path in (skills_md, mirror_md):
            restored = path.read_text(encoding="utf-8")
            self.assertNotIn("CORRUPT", restored)
            self.assertIn("native-skill", restored)
        self.assertFalse((self.pack / "skills" / "native-skill" / "__pycache__").exists())
        self.assertFalse((self.pack / ".agents" / "skills" / "native-skill" / "__pycache__").exists())

        # Local native source override updates both modular source and mirror.
        local_upstream = self.base / "local-upstream"
        _write(
            local_upstream / ".agents" / "skills" / "native-skill" / "SKILL.md",
            "---\nname: native-skill\ndescription: Local\n---\n# Native local v3\n",
        )
        _write(
            local_upstream / ".agents" / "skills" / "native-skill" / "resources" / "rsi-profile.json",
            json.dumps({"schema_version": "1.0", "skill": "native-skill"}) + "\n",
        )
        code, output = self.run_cli(
            "--refresh-native", "--skill", "native-skill", "--native-source", f"native-skill={local_upstream}"
        )
        self.assertEqual(code, 0, output)
        for path in (skills_md, mirror_md):
            self.assertIn("Native local v3", path.read_text(encoding="utf-8"))

        _write(
            local_upstream / ".agents" / "skills" / "native-skill" / "SKILL.md",
            "---\nname: native-skill\ndescription: Local\n---\n# Native local v4\n",
        )
        code, output = self.run_cli(
            "--refresh-native", "--skill", "native-skill", "--native-source", f"native-skill={local_upstream}", "--dry-run"
        )
        self.assertEqual(code, 0, output)
        self.assertIn("[DRY-RUN]", output)
        for path in (skills_md, mirror_md):
            content = path.read_text(encoding="utf-8")
            self.assertIn("Native local v3", content)
            self.assertNotIn("Native local v4", content)
        code, output = self.run_cli("--refresh-native", "--skill", "native-skill")
        self.assertEqual(code, 1)
        self.assertIn("no remote native repository configured", output)


if __name__ == "__main__":
    unittest.main()
