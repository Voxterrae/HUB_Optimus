#!/usr/bin/env python3
"""Run the seven portable console suites with an exact reviewed SDK.

The caller supplies network isolation. Direct local use does not certify it.
Only fixed, sanitized receipts are printed; candidate logs remain temporary.
This runner does not execute Windows binaries, package or contact a provider.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[3]
COMMAND_TIMEOUT_SECONDS = 180
MAX_LOG_BYTES = 8 * 1024 * 1024
SUMMARY_RE = re.compile(r"[0-9]+/[0-9]+ (?:passed|checks PASS|PASS)")


@dataclass(frozen=True)
class Profile:
    name: str
    sdk: str
    cwd: str
    property: str


PROFILES = {
    "net10": Profile("net10", "10.0.403", "products/browser/search", "-p:OptimusUseNet11=false"),
    "net11": Profile("net11", "11.0.100", "products/browser/search/ci/net11", "-p:OptimusUseNet11=true"),
}


@dataclass(frozen=True)
class Suite:
    name: str
    project: str
    expected: int
    suffix: str


SUITES = (
    Suite("host", "products/browser/search/tests/Optimus.Search.Tests/Optimus.Search.Tests.csproj", 79, "passed"),
    Suite("client", "products/browser/windows/tests/Optimus.Search.Tests/Optimus.Search.Tests.csproj", 82, "checks PASS"),
    Suite("remote", "products/browser/search/remote/tests/Optimus.Search.Remote.Tests/Optimus.Search.Remote.Tests.csproj", 19, "passed"),
    Suite("brave", "products/browser/search/providers/brave/tests/Optimus.Search.Brave.Tests/Optimus.Search.Brave.Tests.csproj", 59, "passed"),
    Suite("gateway", "products/browser/search/providers/brave/gateway/tests/Optimus.Search.Brave.Gateway.Tests/Optimus.Search.Brave.Gateway.Tests.csproj", 39, "passed"),
    Suite("core", "products/browser/windows/tests/Optimus.Core.Tests/Optimus.Core.Tests.csproj", 39, "checks PASS"),
    Suite("privacy", "products/browser/windows/tests/Optimus.Privacy.Tests/Optimus.Privacy.Tests.csproj", 28, "PASS"),
)


class VerificationError(Exception):
    """A fixed reason code; never includes candidate output or private paths."""


def get_profile(name: str) -> Profile:
    if name not in PROFILES:
        raise VerificationError("unknown-profile")
    return PROFILES[name]


def validate_effective_properties(output: str, profile: Profile, returncode: int) -> None:
    try:
        properties = json.loads(output)["Properties"]
        if (
            returncode != 0
            or properties["NETCoreSdkVersion"] != profile.sdk
            or properties["TargetFramework"] != f"{profile.name}.0"
        ):
            raise VerificationError("effective-sdk-or-target-mismatch")
    except (ValueError, KeyError, TypeError):
        raise VerificationError("invalid-effective-sdk-or-target-receipt") from None


def validate_suite_output(output: str, expected: int, suffix: str, returncode: int) -> None:
    lines = output.splitlines()
    passes = [line[5:] for line in lines if line.startswith("PASS ")]
    summary = f"{expected}/{expected} {suffix}"
    summaries = [line for line in lines if SUMMARY_RE.fullmatch(line)]
    if (
        returncode != 0
        or not lines
        or lines[-1] != summary
        or summaries != [summary]
        or len(passes) != expected
        or len({name.strip() for name in passes}) != expected
        or any(not name.strip() or not name.isprintable() for name in passes)
        or any(line.startswith("FAIL ") for line in lines)
    ):
        raise VerificationError("incomplete-or-failed-console-suite")


def clean_environment(dotnet: Path, state: Path) -> dict[str, str]:
    directories = ("home", "packages", "http-cache", "nuget-scratch", "tmp", "cache", "config", "data")
    for name in directories:
        (state / name).mkdir(mode=0o700, exist_ok=True)
    return {
        "PATH": f"{dotnet.parent}:/usr/bin:/bin",
        "HOME": str(state / "home"),
        "LANG": "C.UTF-8",
        "TMPDIR": str(state / "tmp"),
        "XDG_CACHE_HOME": str(state / "cache"),
        "XDG_CONFIG_HOME": str(state / "config"),
        "XDG_DATA_HOME": str(state / "data"),
        "DOTNET_ROOT": str(dotnet.parent),
        "DOTNET_HOST_PATH": str(dotnet),
        "DOTNET_CLI_HOME": str(state / "home"),
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_NOLOGO": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
        "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE": "true",
        "DOTNET_CLI_USE_MSBUILD_SERVER": "false",
        "DOTNET_MULTILEVEL_LOOKUP": "0",
        "DOTNET_EnableDiagnostics": "0",
        "MSBUILDDISABLENODEREUSE": "1",
        "NUGET_PACKAGES": str(state / "packages"),
        "NUGET_HTTP_CACHE_PATH": str(state / "http-cache"),
        "NUGET_SCRATCH": str(state / "nuget-scratch"),
    }


def run_command(command: list[str], cwd: Path, env: dict[str, str], log: Path) -> tuple[int, str]:
    """Bound execution time, kill its own process group on timeout, retain no logs."""
    with log.open("wb") as stream:
        process = subprocess.Popen(
            command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
            stdout=stream, stderr=subprocess.STDOUT, start_new_session=True,
        )
        try:
            returncode = process.wait(timeout=COMMAND_TIMEOUT_SECONDS)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            raise VerificationError("command-timeout-or-interruption") from None
    if log.stat().st_size > MAX_LOG_BYTES:
        raise VerificationError("candidate-log-too-large")
    try:
        output = log.read_text(encoding="utf-8", errors="strict")
    except UnicodeError:
        raise VerificationError("candidate-log-not-utf8") from None
    return returncode, output


def project_assets(projects: list[Path]) -> list[Path]:
    """Inspect every directly declared project dependency, rejecting escape paths."""
    seen: set[Path] = set()

    def visit(path: Path) -> None:
        path = path.resolve(strict=True)
        if not path.is_relative_to(ROOT) or path.suffix != ".csproj":
            raise VerificationError("project-reference-outside-reviewed-tree")
        if path in seen:
            return
        seen.add(path)
        for item in ET.parse(path).getroot().iter():
            if item.tag.split("}")[-1] != "ProjectReference":
                continue
            reference = item.get("Include", "")
            if not reference or "$" in reference or ";" in reference or "*" in reference:
                raise VerificationError("unsupported-project-reference")
            visit(path.parent / reference.replace("\\", "/"))

    for project in projects:
        visit(project)
    return sorted(path.parent / "obj/project.assets.json" for path in seen)


def verify_assets(paths: list[Path], target_framework: str | None = None) -> None:
    """Fail if restore acquired a package, retained a feed, or used a fallback."""
    try:
        for path in paths:
            data = json.loads(path.read_text(encoding="utf-8"))
            libraries = data["libraries"]
            targets = data["targets"]
            restore = data["project"]["restore"]
            if not all(isinstance(item, dict) for item in (libraries, targets, restore)):
                raise VerificationError("invalid-assets-structure")
            dependencies = list(libraries.values())
            for target in targets.values():
                dependencies.extend(target.values())
            if any(item.get("type") != "project" for item in dependencies):
                raise VerificationError("unexpected-package-dependency")
            if restore.get("sources") or restore.get("fallbackFolders"):
                raise VerificationError("unexpected-nuget-source-or-fallback")
            if target_framework is not None and (
                set(targets) != {target_framework}
                or set(data["project"]["frameworks"]) != {target_framework}
            ):
                raise VerificationError("restored-target-framework-mismatch")
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        raise VerificationError("missing-or-invalid-assets") from None


def execute_profile(dotnet_argument: str, profile: Profile, receipt: dict) -> None:
    dotnet = Path(dotnet_argument)
    if not dotnet.is_absolute():
        raise VerificationError("dotnet-path-must-be-absolute")
    dotnet = dotnet.resolve(strict=True)
    if not dotnet.is_file() or not os.access(dotnet, os.X_OK):
        raise VerificationError("dotnet-not-executable")
    cwd = ROOT / profile.cwd
    selector = json.loads((cwd / "global.json").read_text(encoding="utf-8"))["sdk"]
    if selector.get("version") != profile.sdk or selector.get("rollForward") != "disable":
        raise VerificationError("sdk-selector-not-exact")

    with tempfile.TemporaryDirectory(prefix="optimus-dotnet-compat-") as temporary:
        state = Path(temporary)
        env = clean_environment(dotnet, state)
        config = state / "NuGet.Config"
        config.write_text(
            "<configuration><packageSources><clear /></packageSources>"
            "<fallbackPackageFolders><clear /></fallbackPackageFolders></configuration>\n",
            encoding="utf-8",
        )
        code, output = run_command([str(dotnet), "--version"], cwd, env, state / "sdk.log")
        if code != 0 or output.strip() != profile.sdk:
            raise VerificationError("sdk-selection-failed")
        receipt["sdkVerified"] = True
        projects = [ROOT / suite.project for suite in SUITES]
        assets = project_assets(projects)
        for suite, project, result in zip(SUITES, projects, receipt["suites"]):
            result["stage"] = "evaluate"
            code, output = run_command([
                str(dotnet), "msbuild", str(project), profile.property,
                "-getProperty:TargetFramework,NETCoreSdkVersion", "-nologo", "-nodeReuse:false",
            ], cwd, env, state / f"{suite.name}-evaluate.log")
            validate_effective_properties(output, profile, code)
            result.update(effectiveSdkVerified=True, targetFramework=f"{profile.name}.0")
            result["stage"] = "restore"
            code, _ = run_command([
                str(dotnet), "restore", str(project), profile.property,
                "--configfile", str(config), "--no-cache", "--force", "--disable-parallel",
                "-p:NuGetAudit=false", "-p:RestoreIgnoreFailedSources=false",
                "-p:RestoreFallbackFolders=", "-p:RestoreAdditionalProjectSources=",
                "-nodeReuse:false", "-m:1",
            ], cwd, env, state / f"{suite.name}-restore.log")
            if code != 0:
                result["status"] = "FAIL"
                raise VerificationError("restore-failed")
            result["stage"] = "restored"
        verify_assets(assets, f"{profile.name}.0")
        receipt["assetsVerified"] = len(assets)

        for suite, project, result in zip(SUITES, projects, receipt["suites"]):
            result["stage"] = "build"
            code, _ = run_command([
                str(dotnet), "build", str(project), profile.property, "-c", "Release",
                "--no-restore", "--no-incremental", "-m:1", "-nodeReuse:false",
                "-p:ContinuousIntegrationBuild=true", "-p:UseSharedCompilation=false",
            ], cwd, env, state / f"{suite.name}-build.log")
            if code != 0:
                result["status"] = "FAIL"
                raise VerificationError("build-failed")
            result["stage"] = "run"
            code, output = run_command([
                str(dotnet), "run", "--project", str(project), profile.property,
                "-c", "Release", "--no-build", "--no-restore", "--no-launch-profile",
            ], cwd, env, state / f"{suite.name}-run.log")
            try:
                validate_suite_output(output, suite.expected, suite.suffix, code)
            except VerificationError:
                result["status"] = "FAIL"
                raise
            result.update(status="PASS", stage="complete", passed=suite.expected)
            receipt["checksPassed"] += suite.expected
        receipt["status"] = "PASS"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dotnet", required=True, help="Absolute path to the exact SDK executable")
    parser.add_argument("--profile", required=True, help="net10 or net11")
    args = parser.parse_args(argv)
    receipt = {
        "schemaVersion": 1,
        "profile": "unknown",
        "sdk": None,
        "sdkVerified": False,
        "status": "BLOCKED",
        "scope": "portable-console-suites",
        "networkIsolation": "not-asserted-by-this-runner",
        "windowsAcceptance": "NOT_RUN",
        "checksPassed": 0,
        "expectedChecks": sum(suite.expected for suite in SUITES),
        "suites": [dict(name=s.name, expected=s.expected, passed=0, status="NOT_RUN", stage="not-started") for s in SUITES],
    }
    try:
        profile = get_profile(args.profile)
        receipt.update(profile=profile.name, sdk=profile.sdk, status="FAIL")
        execute_profile(args.dotnet, profile, receipt)
    except VerificationError as error:
        receipt["reason"] = str(error)
    except (OSError, ValueError, KeyError, ET.ParseError):
        receipt["reason"] = "harness-input-or-filesystem-error"
    if receipt["status"] != "PASS":
        for result in receipt["suites"]:
            if result["stage"] in {"evaluate", "restore", "build", "run"}:
                result["status"] = "FAIL"
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if receipt["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
