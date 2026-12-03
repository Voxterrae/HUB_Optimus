"""Synthetic checks for the hosted relative-NTFS profile. No native tests are run."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "native-pilot-windows.yml"
HELPER = ROOT / "tools" / "ci" / "RelativeNtfsProfile.ps1"
PREVIOUS = (
    "bootstrap-process", "identity-cng", "identity-http", "bootstrap-peer",
    "security-descriptor", "service-identity",
)
# SHA-256 of the six accepted switch bodies on e63f1463, joined in PREVIOUS order.
PREVIOUS_SHA256 = "ce72e2ec417c149ca0ab8411ba0c93c86d3860553147ecd1f9e0d2f0f6e2a601"
# Reviewed test names from #2010 d01a708c, grouped by fixture use, sorted as UTF-8/LF.
REVIEWED = {
    "nativeNames": (15, "9780890bdc2fe113f9a8a6e2e8faae9106c6f5fca9c3fe5d33398375dc03afeb"),
    "pureNames": (13, "19da21e056952cf199068bdd5f31a58ded05b0262ee4a995032a93676471464a"),
}


def digest(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def switch_body(profile):
    text = WORKFLOW.read_text(encoding="utf-8")
    pattern = rf"^            '{re.escape(profile)}' \{{\n.*?^            \}}$"
    matches = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
    assert len(matches) == 1, profile
    return matches[0]


def test_selector_preserves_previous_profiles():
    workflow = yaml.load(WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    selector = workflow["on"]["workflow_dispatch"]["inputs"]["test_suite"]
    assert selector["type"] == "choice"
    assert selector["default"] == "bootstrap-process"
    assert sorted(selector["options"]) == sorted((*PREVIOUS, "relative-ntfs"))
    assert digest(switch_body(profile) for profile in PREVIOUS) == PREVIOUS_SHA256


def test_reviewed_source_pin():
    workflow = yaml.load(WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    steps = workflow["jobs"]["bootstrap-process"]["steps"]
    validator = next(step["run"] for step in steps if step.get("id") == "candidate")
    guard = validator.split("if ($env:TEST_SUITE -ceq 'relative-ntfs') {", 1)[1]
    guard = guard.split("throw 'Relative NTFS requires the reviewed source and owner dispatch on main'", 1)[0]
    reviewed_sha = "1f6beb0f761c48ff47668210f43e2e9b3940a14b"
    assert guard.rstrip().endswith(f"$env:CANDIDATE_SHA -cne '{reviewed_sha}') {{")
    contract = (ROOT / "docs" / "context" / "WORKFLOWS.md").read_text(encoding="utf-8")
    assert f"`{reviewed_sha}`" in contract


def relative_names():
    branch = switch_body("relative-ntfs")
    groups = []
    for variable, (count, expected_digest) in REVIEWED.items():
        declaration = re.search(rf"\${variable}\s*=\s*@\((.*?)\)", branch, re.DOTALL)
        assert declaration is not None, variable
        names = re.findall(r"'(relative_ntfs::tests::[a-z0-9_]+)'", declaration[1])
        assert len(names) == len(set(names)) == count
        assert digest(sorted(names)) == expected_digest
        groups.extend(names)
    assert len(set(groups)) == 28
    return groups


def test_reviewed_roster():
    relative_names()


def parser_cases(names):
    listing = [f"{name}: test" for name in names] + ["28 tests, 0 benchmarks"]
    passed = [f"test {name} ... ok" for name in reversed(names)]
    summary = "test result: ok. 28 passed; 0 failed; 0 ignored; 0 measured; 86 filtered out; finished in 0.01s"
    cases = []

    def add(label, inventory=None, outcomes=None, summaries=None, exit_code=0, cleanup=True):
        cases.append({
            "label": label, "listing": listing if inventory is None else inventory,
            "results": (passed if outcomes is None else outcomes) + ([summary] if summaries is None else summaries),
            "exit": exit_code, "cleanup": cleanup,
        })

    add("valid")
    add("missing inventory", inventory=listing[1:])
    add("duplicate inventory", inventory=[listing[1], *listing[1:]])
    add("unexpected inventory", inventory=["relative_ntfs::tests::unknown: test", *listing[1:]])
    add("missing result", outcomes=passed[1:])
    add("duplicate result", outcomes=[passed[1], *passed[1:]])
    add("unexpected result", outcomes=["test relative_ntfs::tests::unknown ... ok", *passed[1:]])
    add("ignored result", outcomes=[passed[0].replace("... ok", "... ignored"), *passed[1:]])
    add("failed result", outcomes=[passed[0].replace("... ok", "... FAILED"), *passed[1:]])
    add("missing summary", summaries=[])
    add("duplicate summary", summaries=[summary, summary])
    add("inconsistent summary", summaries=[summary.replace("0 ignored", "1 ignored")])
    add("nonzero exit", exit_code=101)
    add("cleanup failed", cleanup=False)
    return cases


@pytest.mark.skipif(not shutil.which("pwsh"), reason="PowerShell 7 is needed for the receipt parser")
def test_parser_accepts_only_complete_success(tmp_path):
    names = relative_names()
    cases = parser_cases(names)
    sample = tmp_path / "input.json"
    sample.write_text(json.dumps({"names": names, "cases": cases}), encoding="utf-8")
    driver = tmp_path / "check.ps1"
    driver.write_text(
        """param([string]$Helper, [string]$Sample)
$ErrorActionPreference = 'Stop'
. $Helper
$inputData = Get-Content -LiteralPath $Sample -Raw | ConvertFrom-Json
$verdicts = [ordered]@{}
foreach ($case in $inputData.cases) {
    try {
        $null = Confirm-RelativeNtfsResults -Expected $inputData.names -Listing $case.listing -Results $case.results -TestExit $case.exit -CleanupSucceeded $case.cleanup
        $verdicts[$case.label] = $true
    } catch {
        $verdicts[$case.label] = $false
    }
}
[Console]::WriteLine(($verdicts | ConvertTo-Json -Compress))
""", encoding="utf-8")
    finished = subprocess.run(
        ["pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(driver), str(HELPER), str(sample)],
        check=True, capture_output=True, text=True, timeout=60,
    )
    assert json.loads(finished.stdout.strip().splitlines()[-1]) == {
        case["label"]: case["label"] == "valid" for case in cases
    }
