# Recibo técnico LAB 0.2.4 unsigned

**Recibo histórico de compilación, anterior a la instalación y las pruebas en el dispositivo.** Las cifras y límites que siguen corresponden a ese momento. Para la evidencia posterior en Android supervisado, consultar [EVIDENCE.md](EVIDENCE.md).

24/12/2026, Madrid. Base fuente exacta LAB0.2.3 SHA256 508812b5458222befac7421daedd197a2f2d096551a19b29145d0fa83a55c03f. Propietario autorizó dos modelos, medidas CPU 1/2/4 y diagnóstico USB restringido.

## Artefacto exacto
Optimus-Phone-LAB-0.2.4-UNSIGNED.apk — 2.755.222 bytes, SHA256 470294f757f08f9791a86be14c5ef07efe8c6a908640233d3abe8650fc364288. Package org.voxterrae.optimus.phone.lab2, versionCode6 versionName0.2.4-lab, minSdk30 target/compile35. Manifest binary sole USE_BIOMETRIC; backup=false, cleartext=false, debuggable=false. MainActivity única Activity exportada, Commander y Diagnostic internas. Provider org.voxterrae.optimus.phone.lab2.synthetic DUMP/grantUriPermissions=false. Sin servicios/receivers ni INTERNET. FLAG_SECURE y LabInsets lifecycle se mantienen. APK unsigned, firma duradera fuera Cloud, sin instalación ni publicación.

ELF ARM64 SHA256 250a378ca399f5a4a6bbcc1ea8b7e5b0672ed9b75b25f2d2dba29bd42f8f3335, PT_LOAD alignment 16KiB, DT_NEEDED solo libandroid/liblog/libm/libdl/libc. JNI real llama.cpp b13545 681ace6c65a042fbd1e29c56ed53346ef83c06df. Compilación y empaquetado con toolchain oficial idéntico al 0.2.2 (ver recibos previos), AAPT2/D8/zipalign, sin modelos en APK.

## Causa y modelos
GGUF original Thinking-2507 only: SHA 3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f, tamaño 2.497.280.480. Host reproducción exacta 64 tokens no EOG (razonamiento en inglés), system-only variante también FAIL. Metadata Think template SHA3802169b2a02b81e6adb7ab4f64f91ff02db753c8c3a64a01c35192d3a61d8d7, sin conditional enable_thinking. Oficial https://huggingface.co/Qwen/Qwen3-4B-Thinking-2507/blob/main/README.md. No se debe fingir no-thinking.
Instruct-2507 only: SHA 85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9, tamaño igual. https://registry.ollama.ai/v2/library/qwen3/manifests/4b-instruct-2507-q4_K_M ; https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/blob/main/README.md. Exact GGUF checksum verificado; plantilla SHA40c21f34cf67d8c760ef72f8ad3ae5afad514299d4b06e91dd9a8d705af7b541. ChatML text-only sin think ni /no_think produjo host '42' EOG2 tokens, instrucción 'prueba local' EOG3, y FALLÓ trivia del color azul+amarillo ('Amarillo') pese EOG. 2/3 exactitud, 3/3 EOG. No afirmar certeza factual. Comparación sintética anterior conservada por separado.

0.2.4 conserva ruta privada Thinking anterior y añade distinta Instruct; import SAF requiere biometría, tamaño y digest exactos, no autooverwrites. Instruct directo selector predeterminado solo ejecuta si importado; Thinking opcional explícito con auténtico prefijo open-think, sin falsa promesa de respuesta directa. Native válida solo modelKind 0/1 y threads 1/2/4; manual 1 hilo. Frame 29 bytes: reason 0 EOG / 1 TOKEN_LIMIT, siete uint32 big-endian prompt_tokens/generated_tokens/load_ms/prepare_ms/prefill_ms/generation_ms/total_ms, UTF8 respuesta. GUI privada no presenta truncado como final. Conserva CPU sin GPU, ctx1024, 64 tokens, 120s native, hash y RAM>=5GiB/thermal <MODERATE/cancelación. No garantizar calidad o velocidad.

## LAB sintético y USB
5 JSON + 3 Instruct fijas 1 hilo: entero 42, palabra verde, instrucción prueba local (no trivia de color). Opcional perfiles 2/4 solo sobre misma pregunta 42; si baseline 1t no PASS EOG42, ambos SKIPPED; si 2t no PASS, 4t SKIPPED. Guardas RAM/thermal/cancel antes de cada run; modelo verificado en lote y worker único BUSY. Biometría fuerte real por lote seleccionado. Resultados incluyen estado, stop_reason, tokens, fases ms; no prompt/output privado. Recibo v2 solo allowlist y conteos, payload_sha256 no firma/atestación.

Provider USB restringido: el usuario abre LAB, decide checkbox perfiles y pulsa «Armar una petición USB (60 s)». Foreground explícito, one-use. Solo UID Binder 2000, paquete com.android.shell y DUMP, método exacto runSynthetic, sin arg/extras. Comando:
adb shell content call --uri content://org.voxterrae.optimus.phone.lab2.synthetic --method runSynthetic
accepted=true solo indica despacho, después biometría presencial. Si no activo/armado/identidad/permiso, denegar/no accepted; no debilitar. No autoexport. Para lectura, el usuario debe pulsar «Autorizar una lectura USB del recibo (60 s)» mientras LAB foreground; luego:
adb shell content call --uri content://org.voxterrae.optimus.phone.lab2.synthetic --method getReceipt
Una lectura consentida y caduca. Sin acceso a archivos, query, insert/delete/update/openFile, otros métodos, extras ni argumentos. Al salir revocación inmediata. SAF guardado voluntario sigue disponible. Ninguna identidad/permisos se relaja; Android real aún no confirmado. Si falla provider, usar botón LAB interno, no run-as/root ni quitar FLAG_SECURE.

## Validación
10/10 source contract, 4/4 wrapper, 5/5 receipt verifier, 8/8 host profile-frame. C++/Java/D8/AAPT/zipalign OK. 0 runtime Android para 0.2.4; resultados de host comparison anteriores acreditan modelo, no app ni ARM64. Fuente auditada sin claves, pesos, APK, caches/logs; Git/PR pendiente revisión humana. Verificación receipt con python3 tests/verify_synthetic_receipt.py archivo.json. No prueba certificada de biometría/USB; no modificar protecciones.
