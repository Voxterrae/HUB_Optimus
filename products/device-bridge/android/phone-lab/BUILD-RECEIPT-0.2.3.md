# Recibo técnico LAB 0.2.3 unsigned
24/12/2026, Madrid. Corrección urgente de arranque Android/HyperOS. Base exacta fuente LAB0.2.2 endurecida SHA256 1cb2c06ece04a93ae716108327a03d220a89724450bd9c09ce7c75b1109821f5; base unsigned 1f3ebf7262a872dbf81808efd892a75236822bfee8d1de431e860eb66e259224.

## Causa reproducible por evidencia
Xiaomi real reportó NPE dos veces, 17:51:07 y 17:51:43 Madrid: PhoneWindow.getInsetsController intentó invocar DecorView.getWindowInsetsController con DecorView null, desde LabInsets.install línea 19, MainActivity.onCreate línea 48. La fuente 0.2.2 consultaba window.getInsetsController antes de setContentView/attach. Nueva prueba estática de regresión observó RED por llamada prematura en fuente base. No se afirma que la puerta ADB fallara por este motivo (no se capturó crash de DiagnosticActivity).

## Parche mínimo
LabInsets.install mantiene insets systemBars|displayCutout e IME; registra listener, setContentView y espera attach de ScrollView real. OnAttachStateChangeListener reacciona a cada attach; scroll.post vuelve a verificar isAttachedToWindow y solo entonces consulta scroll.getWindowInsetsController, opcional y null-safe. Si OEM falla al consultar/aplicar apariencia, se captura RuntimeException y requestApplyInsets continúa. No se usa PhoneWindow.getInsetsController. Main/Commander/Diagnostic siguen utilizando LabInsets.install y FLAG_SECURE. Se aumentan metadata versión/recibo a 0.2.3-lab/code5; no cambia contrato USB ni motor ni Report.
Fuente oficial: https://developer.android.com/develop/ui/views/layout/edge-to-edge ; https://developer.android.com/reference/android/view/View#getWindowInsetsController().

## Artefacto exacto
Optimus-Phone-LAB-0.2.3-UNSIGNED.apk — 2.748.769 bytes SHA256 c9c7e42d82fbc0d6268af506aacfd136a55201e18c46f754160f289207b6028b. Mismo package org.voxterrae.optimus.phone.lab2, versionCode5, versionName0.2.3-lab, minSdk30 target/compile35. Manifest binario sole USE_BIOMETRIC, backup=false, cleartext=false, debuggable=false. Commander y Diagnostic internas, UsbLabEntryActivity DUMP gate intacta, launcher MainActivity exportado. No firma, instalación ni publicación.

Se reutilizó la ELF ARM64 exacta de 0.2.2 endurecida, verificada antes/después SHA256 5ddf48a548a92a5ed18080cba7f5ec959937f2fede6ae64774363889ba9377ca, 7.170.792 bytes, 16KiB page alignment. No se recompiló modelo/NDK ni modificó motor. Clon b13545 y toolchain oficial ya disponible. Build JAVA/recursos con javac Temurin17, D8/AAPT2 y zipalign 35.0.0, verificado ZIP y alineación -P16. Script build-unsigned.sh soporta BASE_APK opcional con hash exacto de APK y ELF para reproducir parche rápido; sin BASE_APK compila nativo desde pin upstream. Incluye licencia MIT y no modelos/pesos.

## Pruebas y límite
RED 1/9 fuente anterior (controlador prematuro); GREEN 9/9 fuente final. 4/4 direct-response wrapper y 4/4 receipt verifier host, 5/5 host C++ response contract. Javac/D8/AAPT/zipalign OK. 0 pruebas Android en Cloud; la corrección de arranque requiere confirmación física. Primero abrir launcher, comprobar título debajo de barras, Commander e internal LAB; abrir/cerrar teclado, rotar, cancelar biometría, volver. Luego prueba USB de acción exacta y rechazo extras según BUILD-RECEIPT-0.2.2.md; no debilitar identidad DUMP/UID/paquete aunque am start no comparta caller. Si falla, botón interno. Recibo sintético 0.2.3/version_code5 conserva payload/hash y checks; sin export automático.

C++ bridge.cpp/direct_response.hpp, Report.java y UsbLabEntryActivity.java idénticos al 0.2.2. Firma duradera por propietario solo en entorno autorizado; no desinstalar 0.2.2 para actualización. No publica Git. No claims de rendimiento ni diagnóstico Android hasta evidencia real.
