# Review evidence — 2026-12-24, supervised private LAB

Candidate APK unsigned SHA-256 `470294f757f08f9791a86be14c5ef07efe8c6a908640233d3abe8650fc364288`; durably development-signed APK SHA-256 `19abace65bf19ba86083f209de679f343a1d6adcb35cd314cf1d2d179e820e5a` (2,765,400 B, APK Signature Scheme v3). APKs/publisher keys are not included. App package `org.voxterrae.optimus.phone.lab2`, versionCode 6 / 0.2.4-lab. Existing 0.1 installation and Thinking file preserved. Signature is laboratory code signing, not founder-key attestation. Installation confirmed on one supervised ARM64 Android target; no device serial, owner identity data or private logs included.

## Actual Android fixture result

Original sanitized receipt `fixtures/xiaomi-synthetic-v2.json` SHA-256 `255b9222dd9fcd85f43a242d82a9af4c32d3004d4ba05f78194e7fb0fef6f030`. The app payload is checksum-only, not signed. Read-back via authorized USB provider and validated with `tests/verify_synthetic_receipt.py`. **10/10 passed; 0 failed; 0 skipped** (five JSON fixtures; five Instruct fixed inference trials). All five generation trials reached EOG. Positive USB dispatch after foreground arming, user-presence biometric callback, explicit one-use receive grant, and consumed-grant denial were observed. Three negative USB controls passed (unarmed request, receipt without consent, unexpected argument rejection); the repeated read after one-use grant was denied. This shows the scoped LAB path, not device-wide protection.

| Fixed trial | Threads | Prompt/generated tokens | Load ms | Prepare ms | Prefill ms | Generation ms | Total ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Integer 42 | 1 | 72/2 | 224 | 36 | 8360 | 285 | 8907 |
| Spanish word | 1 | 68/2 | 172 | 33 | 8357 | 311 | 8875 |
| Short instruction | 1 | 63/3 | 179 | 33 | 7523 | 423 | 8160 |
| Integer 42 | 2 | 72/2 | 187 | 36 | 6058 | 304 | 6586 |
| Integer 42 | 4 | 72/2 | 277 | 48 | 5144 | 183 | 5654 |

Same integer fixture: 4 threads reduced native total by 36.5% vs 1 (one sample/profile; not sustained/cold benchmark). Android thermal status 0 throughout sampled interval; app RSS approximately 2.7 GB, observed CPU ~100/207/400% in three profiles. End-of-test battery 29.7 C, level 80%; battery charging. Values observed in a single controlled session, not device certification or guarantee. Loading may benefit from page cache; do not compare host and phone timings directly or generalize. Six/eight thread, GPU/NPU, longer generation, sustained thermal/power, repeatability, other devices and privacy/security testing remain unverified.

## Contrasts and limitations

0.2.3 historical original receipt SHA-256 `f2cbf662b7e21568b60ee1da052dbe3738bc6565cb181b922fd20e640f754b27`: 5/6 (Qwen Thinking fixed integer FAIL, 0 skipped), with manual 64-token incomplete 20.117 s; host reproduced Thinking-only limitation. Instruct preliminary host comparison 3/3 EOG but 2/3 exact (different ambiguous color question failed); no factual reliability claim. Host actual 0.2.4 harness 5/5 exact (same three fixed formats plus 2/4 threads) on x86_64; not mobile. Build static/host 27/27 (10 source, 4 wrapper, 5 receipt, 8 frame). The preceding 0.2.2 NPE on real Android was corrected by 0.2.3, which remained open after launch; 0.2.4 launch confirmed, not a timed cold boot measure.

No AGI, mobile runtime guarantee, general remote management, arbitrary input over USB, enabled background operations, cross-device cryptographic binding, durable revocation, hardware/owner signature, PQX or deployment. Existing ADB remains separately authorized; stronger Device Bridge security requirements are not satisfied. No repository CI, signature of a Git commit, merger, deployed service or public issue assertion follows from these receipts.
