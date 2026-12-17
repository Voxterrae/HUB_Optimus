"""Exercise both checkout guards with disposable local Git repositories only."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.yaml_contract import safe_load


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "retire-maintenance-branches.yml"
REPO = "Voxterrae/HUB_Optimus"
CHECKOUT = f"https://github.com/{REPO}"
CANONICAL = CHECKOUT + ".git"
OTHER = "https://other.invalid/example"


@unittest.skipUnless(sys.platform.startswith("linux"), "Ubuntu workflow uses Bash and Git")
class TestMaintenanceCheckoutOrigin(unittest.TestCase):
    def test_checkout_origins(self):
        jobs = safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
        for job in ("dry-run", "execute"):
            # Never run the audit, retirement tool or any other workflow step.
            (script,) = [
                step["run"] for step in jobs[job]["steps"]
                if step.get("name") == "Verify dispatch and checkout"
            ]
            cases = (
                ("checkout", CHECKOUT, (), True),
                ("canonical", CANONICAL, (), True),
                ("wrong owner", OTHER, (), False),
                ("multiple fetch", CHECKOUT, ("remote.origin.url", OTHER), False),
                ("explicit push", CHECKOUT, ("remote.origin.pushurl", CHECKOUT), False),
                ("different push", CANONICAL, ("remote.origin.pushurl", OTHER), False),
                ("fetch rewrite", CHECKOUT, (f"url.{OTHER}.insteadOf", CHECKOUT), False),
                ("push rewrite", CHECKOUT, (f"url.{OTHER}.pushInsteadOf", CHECKOUT), False),
            )
            for name, url, config, accept in cases:
                with self.subTest(job=job, case=name), tempfile.TemporaryDirectory() as tmp:
                    self._check(script, tmp, url, config, accept)

    def _check(self, script, tmp, url, config, accept):
        env = {
            "PATH": os.defpath,
            "HOME": tmp,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_ALLOW_PROTOCOL": "",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_REPOSITORY": REPO,
        }

        def git(*args):
            return subprocess.check_output(
                ["git", *args], cwd=tmp, env=env, text=True, timeout=10
            ).strip()

        git("init", "--quiet", "--initial-branch=main")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "--allow-empty", "--quiet", "-m", "fixture")
        head = git("rev-parse", "HEAD")
        git("update-ref", "refs/remotes/origin/main", head)
        env.update(EXPECTED_MAIN_SHA=head, GITHUB_SHA=head)
        git("remote", "add", "origin", url)
        if config:
            git("config", "--add", *config)
        before = git("config", "--get-all", "remote.origin.url")
        result = subprocess.run(
            ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
            cwd=tmp, env=env, text=True, capture_output=True, timeout=10,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0 if accept else 1, output)
        if not accept:
            self.assertIn("::error::Unexpected", output)
        self.assertEqual(git("config", "--get-all", "remote.origin.url"),
                         CANONICAL if accept else before)
