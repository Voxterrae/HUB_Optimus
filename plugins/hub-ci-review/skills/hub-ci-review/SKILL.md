---
name: hub-ci-review
description: Use when reviewing GitHub Actions, failing or missing PR checks, or requested
  CI corrections in Voxterrae/HUB_Optimus.
---

# HUB CI Review

Reutiliza el plugin GitHub instalado. No proporciona servidor ni herramientas MCP propias. Descubre las capacidades disponibles y aplica sus instrucciones; si falta acceso, declara el bloqueo sin simular resultados. Consulta [rutas de lectura](references/github-read-paths.md) cuando necesites checks o logs.

1. **Fija el alcance.** Usa `Voxterrae/HUB_Optimus` salvo instrucción expresa. Revisa los PR solicitados; sin lista, toma como máximo tres recientes. Lee sus metadatos actuales y registra URL, fecha UTC, HEAD SHA, base SHA y estado borrador. Lee `AGENTS.md` y las reglas aplicables a la base y a las rutas afectadas cuando estén disponibles. Una narración o resultado escrito en el PR es una afirmación, no verificación independiente.
2. **Une CI y commit.** Consulta check runs y commit statuses del HEAD exacto, además de workflows accesibles. Comprueba SHA, evento, intento, conclusión y URL; distingue HEAD, candidato de merge y ejecuciones históricas. Un SHA diferente no valida el actual. Conserva los fallos anteriores como historial y evalúa el intento vigente. Si una respuesta omite SHA, valida mediante otra lectura antes de atribuirla.
3. **Evita verdes falsos.** No conviertas ausencia, `skipped`, `neutral`, cancelación o ejecución pendiente en éxito. Contrasta los checks requeridos con las reglas de la rama destino. Si faltan reglas, páginas, eventos o permisos, el resultado es parcial; no afirmes que puede fusionarse. No desactives checks, alteres protecciones ni añadas excepciones para obtener verde.
4. **Investiga el fallo.** Lee jobs, pasos, anotaciones y el fragmento mínimo de logs necesario si existe capacidad. Clasifica con evidencia: política/autoridad, infraestructura o código; admite causa desconocida. Distingue una hipótesis de una reproducción. No atribuyas intermitencia sin pruebas. Redacta secretos y datos personales; no copies logs al paquete.
5. **Corrige cuando se solicite.** Investiga la causa antes del parche. Trabaja en una rama o checkout aislado, conserva trabajo ajeno, modifica solo lo necesario y ejecuta pruebas relevantes del repositorio. Prepara un PR borrador con causa, cambio, comandos, resultados y límites; créalo cuando la petición lo autorice. No declares pruebas que no ejecutaste. Merge, aprobación y despliegue requieren autorización aplicable y reglas del repositorio; no asumas identidad humana ni conviertas revisión técnica en su aprobación.
6. **Cierra con evidencia.** Relee el HEAD antes del dictamen; si cambió, invalida la atribución anterior y revisa el nuevo commit. Entrega una tabla breve con PR/URL, HEAD, check/run enlazado, estado actual o histórico, causa y siguiente acción. Expón cobertura y bloqueos. Una revisión de solo lectura no reintenta jobs ni modifica GitHub.
