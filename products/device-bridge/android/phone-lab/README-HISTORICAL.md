# Optimus Phone LAB 0.2.4

Candidato unsigned con dual modelo exacto, modo Instruct directo, Thinking separado, métricas CPU y USB foreground de un solo uso. Ver BUILD-RECEIPT.md para comandos, límites, hashes y validación. Conserva paquete lab2 y versiónCode6, debuggable=false y firma duradera externa. Historial previo debajo.

# Optimus Phone LAB 0.2.3

Corrección urgente de arranque PhoneWindow NPE: controlador de insets solo desde vista efectivamente adjunta y post guardado. Conserva motor/USB/biometría; mismo package lab2 versionCode5. Ver BUILD-RECEIPT.md. Texto de la entrega anterior preservado a continuación.

# Optimus Phone LAB 0.2.2

**Actualización:** candidato unsigned endurecido (debuggable=false), WindowInsets y pruebas sintéticas con puerta USB DUMP/shell fail-closed. Ver BUILD-RECEIPT.md para comandos, límites, hashes y validación. No desinstalar versiones previas ni firmar con una clave distinta; el paquete lab2 conserva firma duradera. El texto histórico de 0.2.1 sigue debajo para procedencia.

# Optimus Phone LAB 0.2.1 — CPU ARM64, privado y experimental

HUB_Optimus Device Bridge #1933; extensión del laboratorio Android 0.1, preserva el visor JSON (Report.java idéntico). Paquete paralelo autorizado org.voxterrae.optimus.phone.lab2, versionCode 3, label Optimus Phone LAB 0.2.1. Actualiza 0.2.0 en el mismo paquete y con la misma firma de desarrollo; conserva el GGUF importado. No sustituye a org.voxterrae.optimus.phone.lab.debug (0.1). El almacenamiento de Cloud anterior se reprovisionó; no se recreó ni recuperó su clave. El APK de esta entrega es UNSIGNED y requiere firma de desarrollo estable en el entorno designado por el propietario; nunca firma fundadora.

## Alcance real
- Visor JSON reducido anterior, sin cambios de contrato.
- Commander: /help, /estado, /limpiar; /demo y /casos NO integrados. Sin shell, ADB, red, Astra, AWS, credenciales, herramientas ni acciones externas.
- llama.cpp b13545 (681ace6c65a042fbd1e29c56ed53346ef83c06df) integrado vía JNI C API oficial del ejemplo simple; estrategia de carga local compatible con docs/android.md. No se usa directamente el frontend Kotlin oficial ni su NDK beta; compilación CPU ARM64 propia mínima sobre upstream MIT. Licencia upstream incluida. No GPU/NPU.
- El propietario elige un GGUF local mediante selector SAF con EXTRA_LOCAL_ONLY (seleccionar archivo local; el proveedor externo de documentos es responsable de sus propias acciones). Se exige biometría fuerte nativa en cada importación/inferencia; fallo no permite alternativa. Archivo permitido: Ollama Qwen3:4b Q4_K_M, 2.497.280.480 bytes, SHA256 3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f. Fuente oficial https://ollama.com/library/qwen3%3A4b/blobs/3e4cb1417446. No incluir pesos en APK ni repositorio.
- Se copia a fichero temporal privado, calcula hash y tamaño exactos, fuerza fsync, mueve de forma atómica solo si los límites pasan; elimina parcial tras error normal. Antes de inferencia vuelve a verificar SHA exacto. No se muestra un resultado si la operación se cancela. El modelo queda intencionadamente en almacenamiento privado; el prompt y la vista se limpian al salir.
- Temperatura: API Android PowerManager thermal status, no grados ni estimación propia. Se exige listener y estado inferior a MODERATE; listener cancela si MODERATE o superior. RAM preflight >=5 GiB y no lowMemory; no es una cuota de memoria del OS durante la ejecución. Importación requiere espacio libre >= modelo +256 MiB, máximo 10 min. Hash previo a inferencia máximo 120 s. Inferencia CPU un hilo, contexto 1024, prompt máximo 512 tokens/2048 bytes, salida máximo 64 tokens/16KiB, deadline nativo 120 s (abort callback CPU y carga); cancelación cooperativa y no garantía de liberar de inmediato una llamada del runtime. Cada consulta comienza contexto nuevo, usa ChatML con bloque de razonamiento vacío cerrado (modo directo Qwen3) y /no_think. Distingue fin EOG de límite de 64 tokens; una respuesta incompleta o con marcadores de razonamiento no se presenta como respuesta final. Mantiene todos los límites y la validación del modelo.
- Debug experimental: FLAG_SECURE, allowBackup false, no permisos INTERNET/storage/cámara/etc.; solo USE_BIOMETRIC. Launcher exportado; Commander no exportado.

## Construcción reproducible de fuentes
Requiere JDK17 (Temurin 17.0.21.1+2), SDK35 r02 y build-tools35.0.0, NDK estable r28c 28.2.13676358, CMake 3.31.6, Git checkout oficial llama.cpp b13545 en commit exacto indicado, zip/python3. Consultar BUILD-RECEIPT-0.2.0.md para URL y hashes de toolchain; BUILD-RECEIPT.md documenta el nuevo artefacto. Definir ANDROID_HOME, JAVA_HOME, ANDROID_NDK, LLAMA_SOURCE y CMAKE; ./build-unsigned.sh compila exclusivamente unsigned y comprueba ELF, símbolos JNI, permiso, manifest, ZIP y SHA256. No firma ni instala. No Gradle/AGP en esta ruta: utiliza AAPT2/D8/zipalign oficiales y CMake con Android NDK, indicada en docs Android upstream. No se reclama igualdad byte-a-byte entre builds (ZIP timestamps y entorno).

No subir claves, pesos, APK, artefactos generados, caches ni logs privados a Git. La eventual PR borrador debe situar las fuentes en el módulo existente products/device-bridge/android/phone-lab o ruta acordada y vincular issue #1933; no se publica desde laboratorio.

## Validación
3/3 métricas Android fueron confirmadas por el propietario en 0.1. En 0.2 se verificaron 5/5 tests estáticos, compila C++/Java/D8/AAPT/ELF ARM64, empaquetado y alineación. En el Xiaomi del propietario, 0.2.0 instaló y arrancó (ADB Status ok, 169 ms) y el GGUF fue verificado según la confirmación del propietario. La primera consulta generó cuatro líneas de razonamiento en 41,58 s sin respuesta final acreditada. La 0.2.1 corrige el formato y reporta fin por límite; pendiente repetir la misma consulta en Android. Sin resultados de GPU ni temperatura física. La prueba presencial tras firma: abrir vista anterior, importar fixture sintético, comprobar biometría/cancelación, abrir Commander, importar GGUF oficial con tamaño/hash, ejecutar pregunta breve y revisar tiempo/salida/cancelación térmica sin forzar temperatura. Rechazar archivo alterado/incorrecto y no continuar si el terminal reporta memoria/temperatura insuficiente. No desinstalar 0.1.
