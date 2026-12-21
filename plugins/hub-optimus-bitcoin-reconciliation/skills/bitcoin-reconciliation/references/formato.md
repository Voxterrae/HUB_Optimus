# Criterios de conciliación

- Una orden, una cuenta de destino saneada y una ventana UTC [inicio, fin).
  Si una fuente no cubre toda la ventana, aclara qué tramo cubre;
  recorta con evidencia o deja el dato sin comparar. Ni las medias de ventanas
  distintas ni los límites de velocidad prueban trabajo entregado.
- Unidad común: PH/s·h. Para una tasa documentada constante o media sobre todo
  el intervalo, multiplica por las horas cubiertas; divide TH/s por 1000 antes
  de multiplicar. Para tramos compatibles y disjuntos, suma. Usa la misma
  base de medición para orden y entrega: no confundas estimado con aceptado.
- Pago: solo importe liquidado atribuible, neto de las comisiones ya descontadas
  y con referencia documental. Saldo mostrado, devengo, estimación y pago
  no son equivalentes. Una referencia pública ya provista puede anotarse,
  pero no prueba por sí sola el contrato de alquiler o el desglose de un pago
  agrupado. El plugin no comprueba la cadena.
- Coste: alquiler efectivo y otros costes de la ventana (other), incluidas las
  comisiones no descontadas del pago. Si no constan o no se pueden atribuir,
  usa null, no cero. No cuentes dos veces una comisión. No trates un depósito
  no consumido como gasto.
- Valoración: precio EUR/BTC aportado y documentado con fuente y fecha; usa
  una política coherente con la ventana. Si hubo venta, concíliala por separado
  con el importe real de la liquidación; este MVP no hace contabilidad fiscal.
- El programa requiere decimales como texto con punto y satoshis como entero.
  Se permite null para secciones sin evidencia y para costes parciales.
  Source es un localizador para el usuario, no una prueba verificada por
  el programa. Comprueba manualmente pertenencia a la ventana y deduplicación
  antes de introducir cantidades. Presentación monetaria con dos decimales,
  calculada antes de redondear.
- Fórmulas: brecha = entregado − contratado; cobertura = entregado / contratado
  × 100 con denominador positivo; margen valorado = (satoshis netos /
  100 000 000 × EUR/BTC) − costes. Una diferencia negativa queda visible.
- El ejemplo sintético arroja 24 contratados, 22 entregados, cobertura 91,67 %,
  pago de 51 000 satoshis valorado en 20,40 €, 21 € de costes y margen de −0,60 €.

## Plantilla 0.2

El archivo de ejemplo usa schema_version 2. Añade a cada línea de orden,
entrega, pago y coste su propia window_utc y la referencia saneada order_ref.
Deben corresponder a la misma orden y al mismo período de trabajo según la fuente.
El pago solo cuenta con status settled y settled_at_utc. Un pago posterior puede
corresponder al período original si el documento lo acredita; su fecha de
liquidación se informa por separado. La valoración requiere at_utc además de
la fuente y el precio. No inventes datos para migrar un archivo anterior.
El campo blockers explica por qué no se usó un registro. El resultado depende
de la atribución que aportes; el script no autentica fuentes ni deduplica archivos.
