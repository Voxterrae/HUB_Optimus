# Optimus Phone LAB 0.2.4 — proposed isolated Android experiment

**Review candidate, not an integrated runtime or production device-management service.** The Device Bridge documentation and [issue #1933](https://github.com/Voxterrae/HUB_Optimus/issues/1933) provide historical context; this native LAB scope requires an explicit new reviewed issue before publication. No existing contracts, CI, platform policy, Kernel or founder-authority rules change. Native mobile execution remains outside the runtime guarantee.

This isolated, offline Android package pairs a local report viewer with fixed synthetic inference tests and local Qwen models. On one supervised physical ARM64 Android handset on 2026-12-24, 10/10 fixed tests passed after a strong Android biometric callback. The receipt is a checksum-protected synthetic record, not a signed attestation, identity proof or guarantee of factual correctness. See `EVIDENCE.md` for exact measurements and qualifications.

## Model identities

- Thinking-2507 only: SHA-256 `3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f`, 2,497,280,480 bytes. Source: https://ollama.com/library/qwen3:4b/blobs/3e4cb1417446. Its actual GGUF metadata says Thinking 2507; `/no_think` is not a supported switch for this model. Earlier fixed tests reached the 64-token limit, even with 42 appearing amid reasoning.
- Instruct-2507 only: SHA-256 `85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9`, 2,497,280,480 bytes. Source tag: https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M. Model card: https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507. Only the exact digest is accepted. Models remain separate, not bundled, and the original Thinking file is not replaced.

## Reproduction

`build-unsigned.sh` requires JDK 17, Android SDK 35/build-tools 35.0.0, NDK r28c, CMake 3.31.6, and the pinned llama.cpp b13545 commit `681ace6c65a042fbd1e29c56ed53346ef83c06df`; upstream MIT license in `native/LLAMA-LICENSE.txt`. Build generates unsigned artifacts only. Check the original build receipts for toolchain details and the source ancestry. No APK, GGUF, signing keys, password files, device IDs or private histories belong in this tree. Archive source SHA-256: `c0db38fc224540f7e0295e8cb137c6a1a4afd86b765edf824044b1109cc38c45`; original README preserved as `README-HISTORICAL.md` (historical claims explicitly superseded here).

The LAB is restricted to fixed synthetic fixtures, no arbitrary device commands, network, GPU/NPU, credentials or runtime integration. Import requires SAF and explicit strong biometrics. `FLAG_SECURE` and `debuggable=false` are retained. The USB-provider shell UID/DUMP check, foreground and single-use 60-second grants were tested on the supervised target; it does not isolate unrestricted legacy ADB, implement cryptographic device enrollment/CryptoObject signatures, persistent replay rejection, or fulfil the broader Device Bridge authentication design. No claim of production, biometric attestation, hardware identity or repository authority is made.

The inference loop protects RAM/thermal and caps 64 output tokens, 1024 context and 120 s native deadline. Cancellation is cooperative. 1/2/4 thread profile tests run on the fixed integer fixture; do not extend or bypass the limits without separately scoped tests. Never use a model as the sole authority for calculations, facts or actions.

Read `BUILD-RECEIPT.md` and `EVIDENCE.md` before running. Only a separate owner-approved review can authorize publication, integration or further capability beyond this experiment.
