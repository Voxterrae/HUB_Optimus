# HUB_Optimus · Voxterrae — LAB Android 0.2.7 unsigned
25/12/2026, Madrid. Private build and host verification, not installed or signed.

## Scope and artifacts

Baseline source 0.2.6 archive SHA-256
`13ab4a645b4a173e653c756cfe718cae06a76245d1aa9b009db7064bc99afed1`.
Main reference 178846ae42e17db7f72831464d945e882956512d; no canonical changes.
17-file delta solely within independent LAB source. Source restored after the
Cloud unexpectedly reprovisioned; preserved exact checkpoint before second build.
No X270, remote branch, Git commit, push, PR update, release, signing, installation,
production service, credentials, AWS, GPU/NPU or live model inference.

- Source checkpoint `Optimus-Phone-Android-LAB-0.2.7-source-checkpoint.tar.gz`,
  64,005 bytes, SHA-256 `0d5415da7a465776389b25ea6279962b7e9dfa2a81df9aa2bb43d9734b88413f`.
  Verified BYTE IDENTICAL to the source files used for the successful build.
- Delta `Optimus-Phone-LAB-0.2.7-source-delta.patch`, 71,268 bytes,
  SHA-256 `f312673a12a29c030e51e65fd97478f912e216e618a31aabae57f001a8234e16`.
  `git apply --check --whitespace=error` on exact base, and reverse check PASS.
- APK `Optimus-Phone-LAB-0.2.7-UNSIGNED.apk`, 2,762,984 bytes,
  SHA-256 `57e05c3722299d81d8e13d84abb493f6a1a709ce4898de7bb4adde3871f3c873`.
- Stripped ARM64 ELF `liboptimus_llama.so`, 7,176,096 bytes,
  SHA-256 `905951cf224e3a4f5e681f4d5bd7633d69b91fe1c6591a71a15788c1250ce781`.
- Full build log SHA-256 `432abc0bcf07f53597fbf76a438f506c4eef929d95529067ee23e49c38ad165d`.

## Toolchain and APK checks

Five official downloads checked exactly: NDK r28c
`dfb20d396df28ca02a8c708314b814a4d961dc9074f9a161932746f815aa552f`;
SDK platform 35 r02
`0988cacad01b38a18a47bac14a0695f246bc76c1b06c0eeb8eb0dc825ab0c8e0`;
build-tools 35.0.0
`bd3a4966912eb8b30ed0d00b0cda6b6543b949d5ffe00bea54c04c81e1561d88`;
CMake 3.31.6
`5a1133ff103c71eb5120e2cc3de922733e7d8a26a98ae716397e8676adb367bf`;
Temurin JDK 17.0.21.1+2
`0b0ac5eab6db6abaec68c9913bcddb31321e5da411c45073d520d9c125e6f7b4`.
llama.cpp b13545 HEAD exactly `681ace6c65a042fbd1e29c56ed53346ef83c06df`.
Full Android Java preflight and original build-unsigned.sh exit 0.
Existing LabInsets deprecation notice, not an error.

AAPT: package org.voxterrae.optimus.phone.lab2, versionCode 9,
versionName 0.2.7-lab, minSdk 30, target/compileSdk 35. Only
USE_BIOMETRIC permission, no INTERNET; debuggable=false, allowBackup=false,
usesCleartextTraffic=false; same internal Commander/Diagnostic, launcher
Main, DUMP-protected one-use USB provider, grantUriPermissions=false.
ELF64 AArch64: four LOAD segments all alignment 0x4000 (16KiB);
NEEDED libandroid/liblog/libm/libdl/libc only. JNI symbols nativeRun,
nativeBenchmarkRun and nativeCancel present.
zipalign -c -P 16 4 PASS; ZIP integrity PASS. No keys, models, APK
signature block or META-INF signature files contained. apksigner verify
exits 1 with missing META-INF/MANIFEST.MF (expected unsigned), not an
installation-ready signed artefact. No account or signing key accessed.

## TDD and verification

- Original RED: five new static contract tests failed on old source;
  native and JVM tests found missing split API, independently confirmed.
  v4 validator RED rejected valid new receipt with old v3 schema.
- Final Python unittest suite 67/67 PASS, including 19 v4 verifier
  cases and all v2/v3 receipt regressions.
- JVM pure policies: 40/40 new split-profile cases, 20/20 retained cases.
- C++ host: 8/8 frame, 5/5 direct-response, 12/12 split-allowlist.
  These are host/static checks, not Android or model execution.
- v2/v3 validators unchanged byte for byte; original synthetic v2
  fixture revalidated 10/10 and v3 23/23, original hashes retained.
- v4 synthetic extreme fixture: 10,731 bytes (<16KiB), 23/23 accepted;
  do not call it physical evidence. Independent reviewer found no
  blocker in Java↔v4 schedule, opt-ins, stop chain, thermal/rate and
  median/checksum contract (static inspection only).
- Profiles batch/generation: 4/4 baseline; explicit 6/4,6/6 opt-in;
  8/4 and 8/8 separately selected before biometric batch.
  Three blocks rotated ABCDE, BCDEA, CDEAB; selected profiles stop on
  previous non-PASS, excluding predetermined opt-outs. All quality
  checks before benchmark; per-run max(batch,gen) gates and high guard;
  3-second pauses, 480-second total and min(120s, remaining) native.
  Fixed prompt/model and frame unchanged, manual Commander remains 1/1.
- Receipt v4 exact schema/version, two thread dimensions, block,
  ordinal, opt-in and checksum; strict duplicate rejection at every
  level, rates/counts/medians recalculated. No device attestation.

## Limits and next decision

ZERO physical Android experiments on 0.2.7; zero actual 0.2.7 model
inference tests, no proof of performance, battery life, thermal
safety in device operation, biometric interaction or cancellation on
a handset. Prior 0.2.6 physical results do not validate this build.
Android package/ELF/host checks do not replace supervised runtime.
The current file is unsigned; separate authorized durable development
signing and installation are required before device trials. Review
exact hashes, preserve data, use the fixed controlled matrix and
cancel on safety gate. No development signing is owner attestation.
