# Review evidence — 2026-12-25, supervised private LAB 0.2.7

## 0.2.7 — split prefill/generation experiment

The exact private cross-built source checkpoint SHA-256 `0d5415da7a465776389b25ea6279962b7e9dfa2a81df9aa2bb43d9734b88413f` (64,005 bytes) and unsigned APK SHA-256 `57e05c3722299d81d8e13d84abb493f6a1a709ce4898de7bb4adde3871f3c873` (2,762,984 bytes) are documented in [BUILD-RECEIPT-0.2.7.md](BUILD-RECEIPT-0.2.7.md). The latter is deliberately preserved as a historical pre-sign and pre-device record. The original build used the exact 0.2.6 private source archive, SHA-256 `13ab4a645b4a173e653c756cfe718cae06a76245d1aa9b009db7064bc99afed1`. The current repository proposal is based on PR #2272 head `79f66e97c3b3064cf16ed0c5cac96caaff81b27c`, root tree `9eaf6437ae40216ecd48cfcd48f09132e79c0789`, then open and not merged. It preserves all earlier evidence; the compiled implementation and test files are byte-identical to the build checkpoint. Archive hashes are not commit/tree hashes.

A subsequent, separately authorized development-signed APK (package unchanged, versionCode 9 / 0.2.7-lab) was tested in one supervised handset session. Reported signed APK SHA-256 `342976cce419b7e224267ffd517600744d146373f26a7245515b0a15c227c1ba`, 2,769,496 bytes. Development signing is not device or founder attestation. The original sanitized receipt [xiaomi-synthetic-v4-0.2.7.json](fixtures/xiaomi-synthetic-v4-0.2.7.json), SHA-256 `b72715b3f2e367eadfccc2c7c4ea3d087196163d6f80dca3b360afdeaa4c8e05`, 10,497 bytes, passes the separate strict v4 verifier with **23 PASS, 0 FAIL, 0 SKIPPED** (5 JSON checks, 3 quality runs and 15 repeated runs). All 18 inference trials reached exact EOG. All three opt-ins were true. Checksum-only; not a signed attestation. No APK, key, certificate material, device ID, user text, real prompt or private logs included.

| Batch / generation threads | Samples | Prefill median ms | Gen median ms | Total median ms | Total range ms | Gen median tokens/s |
|---|---:|---:|---:|---:|---:|---:|
| 4 / 4 | 3/3 | 8640 | 994 | 10037 | 7853–10096 | 9.054 |
| 6 / 4 | 3/3 | 5183 | 989 | 6601 | 6468–6796 | 9.100 |
| 6 / 6 | 3/3 | 5194 | 683 | 6273 | 5884–6676 | 13.177 |
| 8 / 4 | 3/3 | 3895 | 989 | 5261 | 5243–7287 | 9.100 |
| 8 / 8 | 3/3 | 4111 | 672 | 5173 | 5125–5273 | 13.392 |

Every repeated trial used 99 prompt tokens and 9 generated tokens. Medians are across the three exact EOG repeats of each pair. The deterministic blocks ABCDE, BCDEA, CDEAB reduce some order confounding but are not fully counterbalanced, randomized or thermally controlled. The 8/8 median total is 48.5% lower than 4/4 within this session (denominator 10037 ms); the 88 ms difference from 8/4 is small with overlapping ranges. 8/4 prefill was faster by median but its total range broader; no sustained or generalized winner claimed. Maximum observed Android thermal status 0 (NONE, no reported throttling, not temperature or certification); separate end-of-test report 34.9 °C battery sensor and 78% battery, not part of the receipt. Each run reloads the model, with OS page cache, frequencies and scheduling uncontrolled. No cross-device, long-text, sustained, cold-cache, GPU/NPU, power, security or production claims.

The original cross-build passed 152/152 focused host/static checks (67 Python unittest methods, 60 JVM pure-policy checks, 25 C++ checks); no model inference on host. This repository-delta validation separately repeated 152/152 focused host/static checks: 67 Python unittest methods, 25 C++ checks (-std=c++17 -Wall -Wextra -Werror), and 60 JVM pure-policy checks using host JDK 21 compiler module with -source 17 -target 17 (host libraries; --release 17 unavailable; not the original JDK 17 toolchain). It also revalidated all five physical fixture files with their matching verifiers (historical v2 10/10; original v3 23/23; 0.2.6 standard 17 PASS/6 OPT_OUT; 0.2.6 high 23/23; v4 23/23). These are receipt revalidations, not new physical trials. No APK rebuild or new phone tests. The present v4 receipt is distinct from earlier fixtures and the pre-device build receipt's synthetic extreme mock fixture. All historical v2/v3 fixtures and verifiers remain unchanged. The historical 0.2.6 and earlier evidence follows.

---

# Review evidence — 2026-12-24/25, supervised private LAB

## 0.2.6 — version-only build of the corrected selection contract

Source: merged main `178846ae42e17db7f72831464d945e882956512d` (#2270), root tree `705f6eaf11980b745578a58cbc304fb678a01621`, phone-lab tree `239a5e2368de45a4379bdefc18dbe63f580def74`. Built separately in the isolated lab with only version metadata and matching receipt-validator compatibility tests changed; source archive SHA-256 `13ab4a645b4a173e653c756cfe718cae06a76245d1aa9b009db7064bc99afed1`, build-only patch SHA-256 `efe0f28359777b97ab263c8c6dd71f069a3591740e471f674b927759f32ac4ce`. No new capability. Existing USB identity/foreground/one-use gates, biometric protection, exact model allowlist, native limits, guards and source files were retained. See [BUILD-RECEIPT-0.2.6.md](BUILD-RECEIPT-0.2.6.md), a pre-install historical build record.

Unsigned APK SHA-256 `8d597237a5076e7c8f77cf842e485596ffb713e14516ce90e82294fbd09474c9`. The separately supervised development-signed APK SHA-256 was `5e9c3b03b9f7ae18681254fa6ebb155a7f4069bda5d21fe71ca1d7a9483b843a`, app package `org.voxterrae.optimus.phone.lab2`, versionCode 8 / 0.2.6-lab. Development signing is not a founder or hardware identity signature. The repository proposal includes no APK, certificate/key material, private logs, real model prompts or device identifiers.

Both original sanitized synthetic receipts below were obtained in separate authorized supervised tests on 2026-12-25 and independently passed the strict v3 host validator, including exact version pair, recursive duplicate-key rejection, fixed schema/field allowlist, profile sequence, rates, medians and recomputed checksum. They are checksum-only, not signed attestation.

| Physical session | Original receipt SHA-256 | PASS / FAIL / SKIPPED | EOG fixed trials |
|---|---|---:|---:|
| Standard, high-profile opt-in disabled | `f3a09172913c8579536ea8af50f692e87cc08f3baff9403dc7c2b37d772b941b` ([fixture](fixtures/xiaomi-synthetic-v3-0.2.6-standard.json)) | 17 / 0 / 6 | 12/12 |
| High, separate opt-in enabled | `ae6e356677356a28df31294fc184b0c8f42017e64cb6569cde9385c6b5bb43e5` ([fixture](fixtures/xiaomi-synthetic-v3-0.2.6-high.json)) | 23 / 0 / 0 | 18/18 |

The standard session completed five JSON fixtures, three quality trials and nine standard-profile repeated trials; all six skips were **OPT_OUT only for the three repetitions at 6 and 8 threads**. No 1/2/4 opt-out. The high session completed the same fixtures plus all six high-profile repeats. All selected repeated cases reached exact EOG. Each profile included three repeats of the same synthetic Spanish record (9 generated tokens), not a sustained/long-text workload.

| Threads | Standard total median ms | Standard generation tokens/s | High median prefill ms | High median generation ms | High median total ms | High median generation tokens/s |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 21,035 | 4.377 | 17,852 | 2,097 | 20,380 | 4.291 |
| 2 | 16,927 | 4.851 | 13,556 | 1,728 | 15,758 | 5.208 |
| 4 | 9,679 | 8.946 | 7,380 | 945 | 8,703 | 9.523 |
| 6 | OPT_OUT | — | 5,303 | 699 | 6,449 | 12.875 |
| 8 | OPT_OUT | — | 4,198 | 841 | 5,450 | 10.701 |

In the high session, 8 threads had the lowest total median, while 6 had the highest generation median. The maximum Android thermal status observed in both receipts was 0 (NONE: no reported throttling, not temperature or safety certification). In the high session, a separate end-of-test battery temperature observation was 34.4 °C; this value is not a CPU temperature and is not included in the synthetic receipt. Fixed order, model reload, OS cache and scheduling confound comparisons. No sustained/long-text, cross-device, GPU/NPU, factual inference, production or device-wide protection claims.

The unsigned candidate's 76 focused host checks/methods passed (43 Python, 20 JVM, 5 legacy C++ and 8 profile-frame C++); C++/Java/D8/AAPT/zipalign, ARM64 ELF/manifest verified in that original build. The present repository-delta validation reran focused Python and receipt checks, **not** compilation, full repository CI, signing, installation or physical tests. Prior v2 and v3 fixtures remain unchanged and validate; the version bump uses exactly paired version values, no new schema or authority.

The earlier 0.2.5/0.2.4 evidence and #2270 correction record below remain historical, including its pre-0.2.6 statement that no corrected APK had yet been built.

## 0.2.5 — separate supervised experimental benchmark

Development-signed APK SHA-256 `d9cff2efdb3e444b073c0a43ab2d8ce975410241fdbd578bc32183a31003abe0` (2,769,496 bytes), unsigned precursor SHA-256 `768d354a65f336688764a851d067db7675a87ce8554003b4b7177ea4dc26783f` (2,759,918 bytes). The signing receipt SHA-256 is `bbf7f770f0bf48eb64aec4451e2a341057c095a57afe5ac079563cd429179d34`; it records APK Signature Scheme v3, 5/5 original ZIP entries equal and update success, package `org.voxterrae.optimus.phone.lab2`, versionCode 7, 0.2.5-lab. Separate 0.1 application and existing models preserved. Development signing is not founder, device or hardware identity attestation. No APK, signing key, certificate material, device serial, private prompt or private log included. This proposal did not rebuild, sign or install an APK.

Original sanitized receipt `fixtures/xiaomi-synthetic-v3.json`, SHA-256 `6648b7c98584e7db83bbd7ad43c385e4cbdba561b5d3b125657c0a20bc44c9b5`: **23/23 PASS, 0 FAIL, 0 SKIPPED** (five JSON fixtures, three fixed quality trials, fifteen fixed Spanish-record repeats). Five profiles each achieved three exact EOG results (9 generated tokens for the repeated workload). The receipt contains only allowlisted synthetic test states, counts and measurements, not prompts, raw model output or device identifiers. It is checksum-only, not signed or device attestation. The standalone v3 validator revalidated it, as did the separately hardened v2 validator for its historical fixture.

| Threads | Samples | Median prefill ms | Median generation ms | Median native total ms | Median generation tokens/s |
|---:|---:|---:|---:|---:|---:|
| 1 | 3/3 | 16,814 | 3,000 | 20,313 | 3.000 |
| 2 | 3/3 | 12,103 | 1,588 | 14,084 | 5.667 |
| 4 | 3/3 | 6,664 | 931 | 7,981 | 9.667 |
| 6 | 3/3 | 4,950 | 686 | 6,074 | 13.119 |
| 8 | 3/3 | 3,938 | 715 | 5,029 | 12.587 |

In this one fixed short workload, 8 threads had the lowest total median, while 6 had the highest generation median. The maximum Android thermal status observed in the receipt was 0 (NONE: no reported throttling, not physical temperature). Profiles 6/8 are opt-in only after earlier exact PASS results and the additional battery/RAM/CPU/thermal guards. Each run reloads the model; ordering is fixed and the filesystem cache, frequencies and scheduling are not controlled. No sustained, cold-cache, long-text, GPU/NPU or cross-device performance claim. The host x86 validation is separate: 18/18 exact synthetic runs; 57/57 static/host contract cases before the source-only correction. See build receipts; these are prior evidence, not new compilation or device tests for the proposed repository delta.

The strict host correction and regression tests are recorded in [EVIDENCE-HOST-VERIFIER-STRICT.md](EVIDENCE-HOST-VERIFIER-STRICT.md); there is no new APK or device test solely for this correction. The 0.2.4 evidence below is historical and retains its own original scope.

## 0.2.4 — historical supervised experiment

Candidate APK unsigned SHA-256 `470294f757f08f9791a86be14c5ef07efe8c6a908640233d3abe8650fc364288`; durably development-signed APK SHA-256 `19abace65bf19ba86083f209de679f343a1d6adcb35cd314cf1d2d179e820e5a` (2,765,400 B, APK Signature Scheme v3). APKs/publisher keys are not included. App package `org.voxterrae.optimus.phone.lab2`, versionCode 6 / 0.2.4-lab. Existing 0.1 installation and Thinking file preserved. Signature is laboratory code signing, not founder-key attestation. Installation confirmed on one supervised ARM64 Android target; no device serial, owner identity data or private logs included.

## Actual Android fixture result

Original sanitized receipt `fixtures/xiaomi-synthetic-v2.json` SHA-256 `255b9222dd9fcd85f43a242d82a9af4c32d3004d4ba05f78194e7fb0fef6f030`. The app payload is checksum-only, not signed. Read-back via authorized USB provider and validated with the v2 verifier (now `tests/verify_synthetic_receipt_v2.py`). **10/10 passed; 0 failed; 0 skipped** (five JSON fixtures; five Instruct fixed inference trials). All five generation trials reached EOG. Positive USB dispatch after foreground arming, user-presence biometric callback, explicit one-use receive grant, and consumed-grant denial were observed. Three negative USB controls passed (unarmed request, receipt without consent, unexpected argument rejection); the repeated read after one-use grant was denied. This shows the scoped LAB path, not device-wide protection.

| Fixed trial | Threads | Prompt/generated tokens | Load ms | Prepare ms | Prefill ms | Generation ms | Total ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Integer 42 | 1 | 72/2 | 224 | 36 | 8360 | 285 | 8907 |
| Spanish word | 1 | 68/2 | 172 | 33 | 8357 | 311 | 8875 |
| Short instruction | 1 | 63/3 | 179 | 33 | 7523 | 423 | 8160 |
| Integer 42 | 2 | 72/2 | 187 | 36 | 6058 | 304 | 6586 |
| Integer 42 | 4 | 72/2 | 277 | 48 | 5144 | 183 | 5654 |

Same integer fixture: 4 threads reduced native total by 36.5% vs 1 (one sample/profile; not sustained/cold benchmark). Android thermal status 0 throughout sampled interval; app RSS approximately 2.7 GB, observed CPU ~100/207/400% in three profiles. End-of-test battery 29.7 C, level 80%; battery charging. Values observed in a single controlled session, not device certification or guarantee. Loading may benefit from page cache; do not compare host and phone timings directly or generalize. At the 0.2.4 checkpoint, six/eight thread, GPU/NPU, longer generation, sustained thermal/power, repeatability, other devices and privacy/security testing remained unverified.

## Contrasts and limitations

0.2.3 historical original receipt SHA-256 `f2cbf662b7e21568b60ee1da052dbe3738bc6565cb181b922fd20e640f754b27`: 5/6 (Qwen Thinking fixed integer FAIL, 0 skipped), with manual 64-token incomplete 20.117 s; host reproduced Thinking-only limitation. Instruct preliminary host comparison 3/3 EOG but 2/3 exact (different ambiguous color question failed); no factual reliability claim. Host actual 0.2.4 harness 5/5 exact (same three fixed formats plus 2/4 threads) on x86_64; not mobile. Build static/host 27/27 (10 source, 4 wrapper, 5 receipt, 8 frame). The preceding 0.2.2 NPE on real Android was corrected by 0.2.3, which remained open after launch; 0.2.4 launch confirmed, not a timed cold boot measure.

No AGI, mobile runtime guarantee, general remote management, arbitrary input over USB, enabled background operations, cross-device cryptographic binding, durable revocation, hardware/owner signature, PQX or deployment. Existing ADB remains separately authorized; stronger Device Bridge security requirements are not satisfied. No repository CI, signature of a Git commit, merger, deployed service or public issue assertion follows from these receipts.


### PR #2270 — correction of the benchmark selection contract (24 Dec 2026)

The original development-signed APK and the 23/23 physical receipt above are unchanged historical evidence. The reviewed source at parent `5dac0ee4d337b1947b14d9065e84d159f5b6db4d` incorrectly made 2/4 optional and the verifier accepted omitted standard profiles. Review discussions: [runner](https://github.com/Voxterrae/HUB_Optimus/pull/2270#discussion_r5049515019), [verifier](https://github.com/Voxterrae/HUB_Optimus/pull/2270#discussion_r5049515056). Owner authorized a correction and integration subject to clean CI. The candidate removes the 2/4 checkbox, selects 1/2/4 for the biometric-authorized batch, retains the separate unchecked 6/8 opt-in and all preceding-PASS, RAM, thermal, battery, CPU, timing, cancellation and USB protections. The strict v3 verifier denies OPT_OUT for any 1/2/4 run, including the quality fixture; it preserves legitimate model/guard/previous-failure skips and 6/8 opt-outs. The v2 verifier remains unchanged.

RED (Debian): three standard-profile opt-out mutations and the quality opt-out test were accepted by the former verifier; the source contract for default 1/2/4 failed. GREEN: 43/43 focused Python unittest methods, including the additional standard-profile and quality negative cases and 6/8 opt-out compatibility subcases. Independently revalidated original exact v2 fixture 10/10 and v3 fixture 23/23 (hashes unchanged); the pure JVM benchmark policy suite passed 20/20 using JDK 21 with `--release 17`, and the C++ host profile-frame and direct-response tests passed 8/8 and 5/5 respectively. No corrected APK was built, installed, or tested on Android; full repository CI must validate the new signed commit, and future device validation requires a separately versioned and authorized update.
