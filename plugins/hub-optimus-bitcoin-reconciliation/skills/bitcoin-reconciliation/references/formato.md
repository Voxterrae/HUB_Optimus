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

## Versión 0.3 y esquema 2

La [demo](demo.json) sigue funcionando con un solo objeto `payout`. Para varias
liquidaciones de una misma orden sustituye ese campo por una lista `payouts`
no vacía. No combines las dos formas, ni siquiera si una vale `null`.
Ejemplo ficticio de dos pagos que suman los mismos 51 000 satoshis de la demo
al sustituir la propiedad de pago completa por la del siguiente fragmento.

```json
{
  "payouts": [
    {
      "payout_ref": "DEMO-A", "source": "DEMO pool line 2",
      "order_ref": "DEMO-001", "status": "settled", "net_sats": 30000,
      "window_utc": ["2026-01-15T00:00:00Z", "2026-01-16T00:00:00Z"],
      "settled_at_utc": "2026-01-16T00:15:00Z"
    },
    {
      "payout_ref": "DEMO-B", "source": "DEMO pool line 3",
      "order_ref": "DEMO-001", "status": "settled", "net_sats": 21000,
      "window_utc": ["2026-01-15T00:00:00Z", "2026-01-16T00:00:00Z"],
      "settled_at_utc": "2026-01-17T02:00:00Z"
    }
  ]
}
```

- Atribuye cada línea de orden, entrega, pago y coste por su propia evidencia
  de `order_ref` y `window_utc`. Las dos deben coincidir exactamente con el
  caso. Una liquidación posterior al trabajo es válida si está documentada.
  Cada pago necesita `status` igual a `settled` y `settled_at_utc`. La valoración
  común requiere fuente, precio positivo y `at_utc`. Se conservan las fechas
  individuales en `settlements`. Solo se da una fecha general con un único pago.
- En una lista, cada `payout_ref` debe identificar un pago en origen y cada
  `source` debe localizar una fila distinta. Un archivo puede aportar varias
  filas. El control de duplicados normaliza Unicode (NFKC), mayúsculas y
  espacios. Evita caracteres de control o formato invisibles. La coincidencia
  de importe y hora por sí sola no prueba duplicidad.
- Una referencia o una línea de origen repetida bloquea el lote entero,
  aunque cambie el importe. Ante un pago dudoso, pendiente, sin identificador
  o ajeno al período, revisa el justificante. No se descarta ni se suma
  automáticamente ninguna fila del lote. Los índices empiezan en cero.
- Si falta `rental` u `other`, consulta `missing_cost_fields` y solicita la
  partida pendiente. El cero explícito como texto es válido si está acreditado.
  Las claves JSON duplicadas y los campos desconocidos se rechazan.
- Solo se cierra el margen si `blockers` está vacío. Una orden de trabajo
  cero, una base distinta o una entrega sin atribuir también impiden el
  cierre. Una entrega inferior a la contratada sí es comparable si se ha
  medido con la misma base. Las cantidades se redondean al céntimo más
  próximo, con empate al par, después de calcular.
- El control se limita al caso recibido. No hay historial entre ejecuciones
  ni autenticación de documentos. Si cambian a la vez la referencia y el
  localizador de un pago, contrasta los originales antes de incluirlo.

Desde la carpeta de la skill ejecuta `python3 -B -m unittest discover -s scripts`
para comprobar los casos de regresión sin conexión.
