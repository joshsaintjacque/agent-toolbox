from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts/install.py"
VALIDATE = ROOT / "scripts/validate.py"


class RepositoryTests(unittest.TestCase):
    def run_python(
        self,
        script: Path,
        *args: str,
        env: dict[str, str] | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        merged_env = os.environ.copy()
        if env:
            merged_env.update(env)
        result = subprocess.run(
            [sys.executable, str(script), *args],
            cwd=ROOT,
            env=merged_env,
            text=True,
            capture_output=True,
            check=False,
        )
        if check and result.returncode != 0:
            self.fail(
                f"command failed: {script} {' '.join(args)}\n"
                f"stdout:\n{result.stdout}\n"
                f"stderr:\n{result.stderr}"
            )
        return result

    def test_validation_script_passes(self) -> None:
        result = self.run_python(VALIDATE)
        self.assertIn("validation passed", result.stdout)

    def test_review_required_skills_are_not_migrated(self) -> None:
        excluded = {
            "frontend-design",
            "frontend-skill",
            "hatch-pet",
            "journey",
            "playwright",
            "playwright-interactive",
            "screenshot",
        }
        migrated = {path.name for path in (ROOT / "skills").iterdir() if path.is_dir()}
        self.assertTrue(excluded.isdisjoint(migrated))

    def test_user_install_symlink_copy_dry_run_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            env = {"HOME": str(home)}

            self.run_python(INSTALL, "--scope", "user", "--target", "all", "--dry-run", env=env)
            self.assertFalse((home / ".agents").exists())
            self.assertFalse((home / ".claude").exists())

            self.run_python(INSTALL, "--scope", "user", "--target", "all", "--symlink", env=env)
            agents_skill = home / ".agents/skills/blog-outline-expander"
            claude_skill = home / ".claude/skills/blog-outline-expander"
            self.assertTrue(agents_skill.is_symlink())
            self.assertTrue(claude_skill.is_symlink())
            self.assertFalse((home / ".gemini/skills/blog-outline-expander").exists())
            self.assertFalse((home / ".codeium/windsurf/skills/blog-outline-expander").exists())

            self.run_python(INSTALL, "--scope", "user", "--target", "all", "--uninstall", env=env)
            self.assertFalse(agents_skill.exists())
            self.assertFalse(claude_skill.exists())

            self.run_python(INSTALL, "--scope", "user", "--target", "agents", "--copy", env=env)
            copied_skill = home / ".agents/skills/blog-outline-expander"
            self.assertTrue(copied_skill.is_dir())
            self.assertFalse(copied_skill.is_symlink())

            conflict = self.run_python(
                INSTALL,
                "--scope",
                "user",
                "--target",
                "agents",
                "--copy",
                env=env,
                check=False,
            )
            self.assertNotEqual(0, conflict.returncode)
            self.assertIn("already exists", conflict.stderr)

            self.run_python(
                INSTALL,
                "--scope",
                "user",
                "--target",
                "agents",
                "--copy",
                "--force",
                env=env,
            )

            self.run_python(
                INSTALL,
                "--scope",
                "user",
                "--target",
                "gemini-native,windsurf-native",
                "--symlink",
                env=env,
            )
            self.assertTrue((home / ".gemini/skills/blog-outline-expander").is_symlink())
            self.assertTrue((home / ".codeium/windsurf/skills/blog-outline-expander").is_symlink())

    def test_project_install_adapters_force_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)

            self.run_python(
                INSTALL,
                "--scope",
                "project",
                "--project",
                str(project),
                "--target",
                "all",
                "--symlink",
            )

            self.assertTrue((project / ".agents/skills/conventional-commit").is_symlink())
            self.assertTrue((project / ".claude/skills/conventional-commit").is_symlink())
            self.assertFalse((project / ".gemini/skills/conventional-commit").exists())
            self.assertFalse((project / ".windsurf/skills/conventional-commit").exists())
            self.assertTrue((project / ".cursor/rules/repo-hygiene.mdc").is_file())
            self.assertTrue((project / "AGENTS.md").is_file())
            self.assertTrue((project / ".github/copilot-instructions.md").is_file())
            self.assertTrue((project / ".github/instructions/repo-hygiene.instructions.md").is_file())
            self.assertTrue((project / ".continue/prompts/review-changes.prompt").is_symlink())

            conflict = self.run_python(
                INSTALL,
                "--scope",
                "project",
                "--project",
                str(project),
                "--target",
                "all",
                "--symlink",
                check=False,
            )
            self.assertNotEqual(0, conflict.returncode)
            self.assertIn("already exists", conflict.stderr)

            self.run_python(
                INSTALL,
                "--scope",
                "project",
                "--project",
                str(project),
                "--target",
                "all",
                "--symlink",
                "--force",
            )

            self.run_python(
                INSTALL,
                "--scope",
                "project",
                "--project",
                str(project),
                "--target",
                "all",
                "--uninstall",
            )
            self.assertFalse((project / ".agents/skills/conventional-commit").exists())
            self.assertFalse((project / ".claude/skills/conventional-commit").exists())
            self.assertFalse((project / ".cursor/rules/repo-hygiene.mdc").exists())
            self.assertFalse((project / ".github/copilot-instructions.md").exists())
            self.assertFalse((project / ".continue/prompts/review-changes.prompt").exists())

    def test_hooks_require_explicit_include_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            env = {"HOME": str(home)}

            self.run_python(INSTALL, "--scope", "user", "--target", "all", env=env)
            self.assertFalse((home / ".agent-toolbox/hooks").exists())

            self.run_python(INSTALL, "--scope", "user", "--target", "all", "--include-hooks", env=env)
            self.assertTrue((home / ".agent-toolbox/hooks/secret-scan-pre-tool.example.json").is_symlink())


if __name__ == "__main__":
    unittest.main()

