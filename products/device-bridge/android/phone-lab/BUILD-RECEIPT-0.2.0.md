# Recibo técnico LAB 0.2 unsigned
24/12/2026, Madrid. Autorización explícita de propietario: SDK oficial aceptado previamente, licencia NDK idéntica Android SDK; aplicación 0.2 paralela y firma duradera fuera Cloud. No acciones de firmware, teléfono, Cloud de pago ni publicación.

## Artefacto exacto unsigned
Optimus-Phone-LAB-0.2.0-UNSIGNED.apk, 2.739.830 bytes, SHA256 7cbe9c8cb5c1422423098e1a92fe35ead90faaac4f5367509a9d3af07b4aaa5a. No es instalable sin firma; no confundir SHA unsigned con posterior APK firmado.
org.voxterrae.optimus.phone.lab2, versionCode 2, versionName 0.2.0-lab, minSdk 30 target/compile35. Manifest binario sole USE_BIOMETRIC, backup=false, cleartext=false, debuggable=true, extractNativeLibs=true, launcher MainActivity exportado, CommanderActivity no exportado. No services/providers/receivers. ZIP integrity y zipalign -P16 comprobados.

ELF lib/arm64-v8a/liboptimus_llama.so, 7.169.296 bytes, SHA256 3fb15462f7314bb665b7713e9ceed54d363afce288fd348b9db6ad9cf49307b7; AArch64, ELF64, PT_LOAD alignment 0x4000 (16KB). DT_NEEDED únicamente libandroid.so/liblog.so/libm.so/libdl.so/libc.so; C++ STL estático. Símbolos JNI exportados nativeRun y nativeCancel. MIT license empaquetada asset. Sin GGUF ni otras ABI. Flags de CMake comprobados OFF: BUILD_SHARED_LIBS upstream, GGML_BACKEND_DL, GGML_CPU_KLEIDIAI, GGML_LLAMAFILE, GGML_NATIVE, GGML_OPENCL, GGML_OPENMP, GGML_RPC, GGML_VULKAN, LLAMA_BUILD_COMMON, LLAMA_OPENSSL. Adaptador compartido JNI propio. No se afirma que otras optimizaciones CPU funcionen en dispositivo.

## Toolchain / procedencia
- llama.cpp upstream oficial: https://github.com/ggml-org/llama.cpp/tree/681ace6c65a042fbd1e29c56ed53346ef83c06df ; tag b13545, git HEAD exacto, MIT; https://github.com/ggml-org/llama.cpp/blob/681ace6c65a042fbd1e29c56ed53346ef83c06df/docs/android.md ; bridge adaptado de ejemplos/simple/simple.cpp y C API include/llama.h.
- Google NDK r28c 28.2.13676358 https://dl.google.com/android/repository/android-ndk-r28c-linux.zip ; publicado SHA1 a7b54a5de87fecd125a17d54f73c446199e72a64 ; medido SHA256 dfb20d396df28ca02a8c708314b814a4d961dc9074f9a161932746f815aa552f.
- SDK platform35 r02 https://dl.google.com/android/repository/platform-35_r02.zip ; SHA1 oficial 0bb560a90a7a2cbd0dd8348224d518b638fe7949 ; local SHA256 0988cacad01b38a18a47bac14a0695f246bc76c1b06c0eeb8eb0dc825ab0c8e0.
- Build tools35.0.0 https://dl.google.com/android/repository/build-tools_r35_linux.zip ; SHA1 oficial 2cfaa0bbb2336e9ec18ed3ecea84fa2e2af607bc ; SHA256 local bd3a4966912eb8b30ed0d00b0cda6b6543b949d5ffe00bea54c04c81e1561d88.
- CMake3.31.6 https://github.com/Kitware/CMake/releases/download/v3.31.6/cmake-3.31.6-linux-x86_64.tar.gz ; SHA256 oficial 5a1133ff103c71eb5120e2cc3de922733e7d8a26a98ae716397e8676adb367bf.
- Eclipse Temurin JDK 17.0.21.1+2 https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.21.1%2B2/OpenJDK17U-jdk_x64_linux_hotspot_17.0.21.1_2.tar.gz ; SHA256 oficial 0b0ac5eab6db6abaec68c9913bcddb31321e5da411c45073d520d9c125e6f7b4.
- Google checksums metadata https://dl.google.com/android/repository/repository2-1.xml.
- Todos 5/5 archives verificados; versiones JDK/CMake/NDK comprobadas; clon exacto. No instalación de sistema. NDK terms https://developer.android.com/ndk/downloads (misma Android SDK License Agreement previamente aceptada).

## Evidencia
5/5 tests estáticos; Report.java idéntico al 0.1 SHA256 bb0824ccf4860503005877aef34d45642df3f51c53e3fc2c05d503a0b9ed249a. C++ configure/compile/link exitoso, javac/D8/AAPT2 exitoso y APK unsigned alineado; 0 pruebas ejecutadas en Android. Sin modelo cargado. Sin firma Cloud, sin secretos, sin APK ni pesos en fuente, sin publicar Git.
