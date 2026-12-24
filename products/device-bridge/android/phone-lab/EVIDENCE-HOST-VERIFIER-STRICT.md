# Corrección source-only del verificador de recibos LAB 0.2.5

> Historical receipt of the original standalone verifier correction; the subsequent repository proposal preserves the reviewed v2 fixture and adds the sanitized v3 fixture under `fixtures/`. No Android rebuild follows from either source delta.
24/12/2026, Madrid. HUB_Optimus Device Bridge · candidato de corrección para revisión, sin cambios de APK, modelo, runtime Android, permisos, firma, Git ni instalación/publicación.

## Origen y alcance
Base fuente exacta archivada: Optimus-Phone-Android-LAB-0.2.5-source.tar.gz SHA256 ce3777f42bf3c6265d31e7c67c45513d57229eaac214c7514df4e9927ded61ef. APK unsigned original SHA256 768d354a65f336688764a851d067db7675a87ce8554003b4b7177ea4dc26783f (no reconstruido en esta revisión; la instalación firmada previa corresponde a la evidencia física gestionada por el agente principal). Se conserva BUILD-RECEIPT.md como recibo histórico, se añade aviso aclaratorio únicamente.

Hallazgo: Python json.loads por defecto conserva el último valor de cada clave repetida. Eso admitía un recibo ambiguo aunque sus campos, conteos y checksum fueran válidos. El checksum es integridad del texto, no firma, identidad o atestación. Se incorpora object_pairs_hook en ambas cargas (envoltura y payload_json) para rechazar cualquier clave repetida en cualquier objeto recursivo, también idéntica o representada mediante escape JSON. Ambos verifiers v2/v3 siguen siendo scripts standalone. No se altera el contrato, las validaciones de métricas o la representación del recibo.

## Pruebas exactas
- RED: 9/9 mutaciones duplicadas no rechazadas por fuente base (envoltura conflictiva, payload idéntico, payload conflictivo con clave escapada, métrica anidada: ambas versiones; mediana anidada: v3). Las dos entradas sintéticas válidas pasaban.
- GREEN: 9/9 mutaciones duplicadas ahora rechazadas con ValueError("duplicate JSON key"), dos entradas válidas siguen aceptadas. El unittest agrupa estas 11 comprobaciones en seis métodos, no confundir 6 métodos con 11 casos.
- Suites existentes reejecutadas: 9/9 v3, 5/5 v2, 11/11 contratos fuente, 4/4 wrapper. No se reejecuta compilación Android ni C++/JVM en esta revisión exclusivamente Python.
- Verificación de dos recibos físicos originales, sin editarlos o regenerar checksum:
  - Receipt-0.2.4-Xiaomi-synthetic.json SHA256 255b9222dd9fcd85f43a242d82a9af4c32d3004d4ba05f78194e7fb0fef6f030: 10/10 PASS, 0 FAIL, 0 SKIPPED.
  - Receipt-0.2.5-Xiaomi-synthetic.json SHA256 6648b7c98584e7db83bbd7ad43c385e4cbdba561b5d3b125657c0a20bc44c9b5: 23/23 PASS, 0 FAIL, 0 SKIPPED. Todos los perfiles 3/3 con recibo checksummed, máximo térmico Android observado 0 (sin throttling reportado, no grados ni garantía).
  - Medianas 0.2.5 del recibo: 1/2/4/6/8 hilos, prefill 16814/12103/6664/4950/3938 ms; generación 3000/1588/931/686/715 ms; total 20313/14084/7981/6074/5029 ms. Generación observada 3.000/5.667/9.667/13.119/12.587 tok/s. 8 hilos tiene menor total en este caso y 6 mayor generación mediana; no afirmar superioridad universal. Tres muestras por perfil, mismo parte sintético y orden fijo, carga/caché no controladas, no certificación física nueva.
  - Los archivos físicos se conservaron en Library de origen; este delta no incluye recibos físicos, claves ni datos personales.

## Reproducción
Aplicar delta a la raíz del tar fuente exacto, con patch -p1 --dry-run seguido de patch -p1 si corresponde al flujo autorizado. Ejecutar python3 -B tests/test_receipt_duplicate_keys.py; python3 -B tests/test_receipt_verifier.py; python3 -B tests/test_receipt_verifier_v2.py; python3 -B tests/test_source_contract.py; python3 -B tests/test_direct_response.py. La revisión de fuente no requiere firmar/reinstalar ni reemplazar la APK estable.
