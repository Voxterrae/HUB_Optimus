"""Failure-boundary tests for the portable .NET compatibility harness."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "products/browser/ci/run-compatibility.py"
SPEC = importlib.util.spec_from_file_location("browser_dotnet_compatibility", RUNNER)
compat = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = compat
SPEC.loader.exec_module(compat)


def transcript(count, suffix="passed"):
    return "\n".join([f"PASS case-{i}" for i in range(count)] + [f"{count}/{count} {suffix}"]) + "\n"


class ConsoleReceiptTests(unittest.TestCase):
    def check(self, output, expected=3, suffix="passed", returncode=0):
        return compat.validate_suite_output(output, expected, suffix, returncode)

    def test_all_three_actual_summary_formats(self):
        for suffix in ("passed", "checks PASS", "PASS"):
            with self.subTest(suffix=suffix):
                self.check(transcript(3, suffix), suffix=suffix)

    def test_exit_zero_without_summary_is_not_success(self):
        with self.assertRaises(compat.VerificationError):
            self.check("PASS case-0\nPASS case-1\nPASS case-2\n")

    def test_partial_run_with_full_claim_is_rejected(self):
        with self.assertRaises(compat.VerificationError):
            self.check("PASS case-0\nPASS case-1\n3/3 passed\n")

    def test_duplicate_case_names_are_rejected(self):
        with self.assertRaises(compat.VerificationError):
            self.check(transcript(3).replace("case-2", "case-0"))

    def test_existing_host_empty_parameter_labels_are_valid(self):
        # These labels are emitted by the real host suite for empty input values.
        self.check(
            "PASS provider preserves accepted base prefix \n"
            "PASS provider rejects invalid language before contacting operator \n"
            "2/2 passed\n",
            expected=2,
        )

    def test_case_name_whitespace_does_not_hide_duplicates(self):
        with self.assertRaises(compat.VerificationError):
            self.check("PASS case-0\nPASS case-0 \nPASS case-2\n3/3 passed\n")

    def test_failure_even_with_successful_final_claim_is_rejected(self):
        with self.assertRaises(compat.VerificationError):
            self.check("FAIL hidden failure\n" + transcript(3))

    def test_nonzero_exit_cannot_be_overridden_by_text(self):
        with self.assertRaises(compat.VerificationError):
            self.check(transcript(3), returncode=1)

    def test_duplicate_summary_and_trailing_noise_are_rejected(self):
        for output in ("3/3 passed\n" + transcript(3), transcript(3) + "unfinished cleanup\n"):
            with self.subTest(output=output), self.assertRaises(compat.VerificationError):
                self.check(output)

    def test_empty_or_control_character_case_name_is_rejected(self):
        for name in ("", " ", "case-\x1b[31m"):
            with self.subTest(name=name), self.assertRaises(compat.VerificationError):
                self.check(transcript(3).replace("case-0", name))

    def test_expected_negative_fixture_diagnostics_are_not_passes(self):
        self.check("Expected TLS negative fixture diagnostic\n" + transcript(3))


class HarnessBoundaryTests(unittest.TestCase):
    def test_effective_sdk_and_target_must_both_match(self):
        profile = compat.get_profile("net11")
        good = {"Properties": {"NETCoreSdkVersion": "11.0.100", "TargetFramework": "net11.0"}}
        compat.validate_effective_properties(json.dumps(good), profile, 0)
        for properties in (
            {"NETCoreSdkVersion": "10.0.403", "TargetFramework": "net11.0"},
            {"NETCoreSdkVersion": "11.0.100", "TargetFramework": "net10.0"},
            {"NETCoreSdkVersion": "11.0.100"},
        ):
            with self.subTest(properties=properties), self.assertRaises(compat.VerificationError):
                compat.validate_effective_properties(json.dumps({"Properties": properties}), profile, 0)
        with self.assertRaises(compat.VerificationError):
            compat.validate_effective_properties(json.dumps(good), profile, 1)

    def test_assets_must_target_the_selected_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project.assets.json"
            value = {"libraries": {}, "targets": {"net10.0": {}}, "project": {"restore": {}, "frameworks": {"net10.0": {}}}}
            path.write_text(json.dumps(value), encoding="utf-8")
            compat.verify_assets([path], "net10.0")
            with self.assertRaises(compat.VerificationError):
                compat.verify_assets([path], "net11.0")

    def test_profiles_keep_default_sdk_and_new_selector_distinct(self):
        baseline = compat.get_profile("net10")
        candidate = compat.get_profile("net11")
        self.assertEqual((baseline.sdk, baseline.property), ("10.0.403", "-p:OptimusUseNet11=false"))
        self.assertEqual((candidate.sdk, candidate.property), ("11.0.100", "-p:OptimusUseNet11=true"))
        self.assertEqual(candidate.cwd, "products/browser/search/ci/net11")
        self.assertEqual(sum(s.expected for s in compat.SUITES), 346)

    def test_unknown_profile_rejected_before_subprocess(self):
        stdout = io.StringIO()
        with mock.patch.object(compat, "run_command") as command, contextlib.redirect_stdout(stdout):
            code = compat.main(["--dotnet", "/does/not/matter", "--profile", "secret-unknown-profile"])
        self.assertNotEqual(code, 0)
        command.assert_not_called()
        receipt = json.loads(stdout.getvalue())
        self.assertEqual(receipt["status"], "BLOCKED")
        self.assertNotIn("secret-unknown-profile", stdout.getvalue())
        self.assertTrue(all(s["status"] == "NOT_RUN" for s in receipt["suites"]))

    def test_environment_discards_credentials_and_proxy(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp)
            with mock.patch.dict("os.environ", {"GITHUB_TOKEN": "private", "HTTPS_PROXY": "private", "MSBuildSDKsPath": "private"}):
                env = compat.clean_environment(Path("/trusted-sdk/dotnet"), state)
            self.assertNotIn("GITHUB_TOKEN", env)
            self.assertNotIn("HTTPS_PROXY", env)
            self.assertNotIn("MSBuildSDKsPath", env)
            self.assertEqual(env["HOME"], str(state / "home"))
            self.assertEqual(env["NUGET_PACKAGES"], str(state / "packages"))
            self.assertEqual(env["DOTNET_HOST_PATH"], "/trusted-sdk/dotnet")
            self.assertEqual(env["DOTNET_CLI_USE_MSBUILD_SERVER"], "false")

    def test_assets_reject_packages_sources_and_fallbacks(self):
        base = {"libraries": {}, "targets": {}, "project": {"restore": {}}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project.assets.json"
            path.write_text(json.dumps(base), encoding="utf-8")
            compat.verify_assets([path])
            mutations = [
                {"libraries": {"foreign/1": {"type": "package"}}, "targets": {}, "project": {"restore": {}}},
                {"libraries": {}, "targets": {}, "project": {"restore": {"sources": {"https://feed.invalid": {}}}}},
                {"libraries": {}, "targets": {}, "project": {"restore": {"fallbackFolders": ["/cache"]}}},
                {"libraries": {}, "targets": {"net11.0": {"foreign/1": {"type": "package"}}}, "project": {"restore": {}}},
                {},
            ]
            for value in mutations:
                with self.subTest(value=value):
                    path.write_text(json.dumps(value), encoding="utf-8")
                    with self.assertRaises(compat.VerificationError):
                        compat.verify_assets([path])

    def test_nonzero_command_output_is_never_exposed(self):
        stdout = io.StringIO()
        with mock.patch.object(compat, "execute_profile", side_effect=compat.VerificationError("sdk-selection-failed")), contextlib.redirect_stdout(stdout):
            code = compat.main(["--dotnet", "/private/path/dotnet", "--profile", "net11"])
        self.assertNotEqual(code, 0)
        self.assertNotIn("/private/path", stdout.getvalue())
        self.assertEqual(json.loads(stdout.getvalue())["status"], "FAIL")

    def test_sdk_patch_mismatch_stops_before_restore(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            cwd = root / "products/browser/search"
            cwd.mkdir(parents=True)
            (cwd / "global.json").write_text('{"sdk":{"version":"10.0.403","rollForward":"disable"}}', encoding="utf-8")
            with mock.patch.object(compat, "ROOT", root), mock.patch.object(compat, "run_command", return_value=(0, "10.0.404\n")) as command:
                with self.assertRaisesRegex(compat.VerificationError, "sdk-selection-failed"):
                    compat.execute_profile(sys.executable, compat.get_profile("net10"), {})
            self.assertEqual(command.call_count, 1)
            self.assertEqual(command.call_args.args[0][-1], "--version")

    def test_command_timeout_is_a_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            state = Path(temporary)
            with mock.patch.object(compat, "COMMAND_TIMEOUT_SECONDS", 0.1):
                with self.assertRaisesRegex(compat.VerificationError, "command-timeout"):
                    compat.run_command([sys.executable, "-c", "import time; time.sleep(20)"], state, {}, state / "timeout.log")

    def test_interrupted_suite_is_failed_and_others_remain_unrun(self):
        def interrupted(_dotnet, _profile, receipt):
            receipt["suites"][0]["stage"] = "run"
            raise compat.VerificationError("command-timeout-or-interruption")

        stdout = io.StringIO()
        with mock.patch.object(compat, "execute_profile", side_effect=interrupted), contextlib.redirect_stdout(stdout):
            code = compat.main(["--dotnet", "/sdk/dotnet", "--profile", "net11"])
        receipt = json.loads(stdout.getvalue())
        self.assertNotEqual(code, 0)
        self.assertEqual(receipt["suites"][0]["status"], "FAIL")
        self.assertTrue(all(s["status"] == "NOT_RUN" for s in receipt["suites"][1:]))


if __name__ == "__main__":
    unittest.main()
