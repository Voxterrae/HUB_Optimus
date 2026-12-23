# Lecturas con GitHub conectado

Descubre los esquemas presentes; los nombres y permisos pueden variar. Estas rutas reutilizan el plugin GitHub y no son herramientas de HUB CI Review.

| Necesidad | Capacidad observada o alternativa de lectura |
| --- | --- |
| HEAD/base y estado del PR | `get_pr_info` con repositorio y número. |
| Workflows del commit | `fetch_commit_workflow_runs`; su contrato limita a eventos de PR y primera página. No representa todos los checks. |
| Commit statuses | `get_commit_combined_status`; una lista vacía no implica éxito y no sustituye check runs. |
| Check runs | Si `fetch` admite la ruta, GET `https://api.github.com/repos/{owner}/{repo}/commits/{sha}/check-runs?per_page=100`; inspecciona `total_count` y pagina cuando haga falta. Conserva el `head_sha` de cada check. |
| Run y cobertura de eventos | GET de la colección o run de Actions mediante `fetch`, cuando esté admitido. Valida `head_sha`, `event` y `run_attempt`. |
| Fallo concreto | `fetch_workflow_run_jobs`, `fetch_workflow_job_steps`, `fetch_workflow_job_logs`; los jobs pueden limitarse a primera página y último intento. Lee solo lo necesario. |
| Reglas y archivos | `fetch_file` en ref conocido; `fetch` puede admitir rulesets o protección. Falta de permiso administrativo no demuestra ausencia de protección. |

No uses endpoints no admitidos ni descargues artefactos para una revisión básica. Ante truncación, falta de paginación, logs caducados o permisos insuficientes, registra la limitación y solicita únicamente la evidencia necesaria para resolverla. No persistas credenciales, información privada ni logs en este paquete.
