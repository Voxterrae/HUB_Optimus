# Empaquetador Optimus Browser 0.3.3 alpha

Python 3.9+ de biblioteca estándar y `git` en PATH. Empaqueta una publicación ya compilada; no ejecuta, instala ni firma el producto. El ZIP original 0.2 y su manifest de importación permanecen como evidencia histórica.

Desde `products/browser/windows`:

```sh
python3 tools/release/package_optimus.py \
  --source-root "$PWD" \
  --search-source-root "$PWD/../search" \
  --binary-root /ruta/a/publish-win-x64 \
  --output-dir /ruta/a/entrega \
  --metadata /ruta/a/metadata.json
```

Ambas raíces de fuentes son obligatorias y pueden ser subdirectorios de un único repositorio Git. `git ls-files --cached` determina sus nombres; se leen los bytes actuales del árbol de trabajo, no los de un commit declarado. Revisar el estado Git y registrar diferencias intencionadas antes de distribuir. Los IDs de metadatos no certifican por sí solos un árbol limpio.

La salida debe estar fuera de todas las entradas. El éxito devuelve 0; validación fallida 1 y argumentos inválidos 2. Primero crea/verifica un ZIP temporal; un rechazo no reemplaza una entrega anterior. Produce:

- `Optimus_Browser_Windows_0.3.3_alpha.zip`
- `Optimus_Browser_Windows_0.3.3_alpha.zip.sha256`

## Layout congelado de esta entrega

Todo queda bajo `Optimus_Browser_0.3.3_alpha/`:

| Ruta | Contenido |
| --- | --- |
| `Optimus.exe`, `Optimus.dll`, runtime | Navegador nativo autocontenido Windows x64. |
| `Search/Optimus.SearchHost.exe`, DLL y runtime | Servicio separado autocontenido Windows x64. |
| `Search/index.json` | Tres ayudas públicas, importadas por el CLI real desde Source/Search/catalog/optimus-help.json. Corpus finito, no resultados web. |
| `Diagnostics/Optimus.Windows.Smoke.exe`, DLL y runtime | Diagnóstico autocontenido; no es ejecución Windows ya realizada. |
| `Test-OptimusWindows.ps1` | Entrada Windows PowerShell 5.1; servicio aislado por defecto, GUI solo en usuario desechable. |
| `Source/Windows/` | Archivos Git seleccionados del módulo Windows. |
| `Source/Search/` | Archivos Git seleccionados del módulo Search. |
| `GUIA_0_3_3.md`, `Search/README.md`, `Search/docs/` | Ayuda, protocolo, evidencia y revisión IA. |
| `third-party/` | Avisos originales .NET, WPF, WebView2 y avisos oficiales ASP.NET Core. |
| `LEEME.txt`, `VALIDACION.md`, `DECISIONES.md` | Uso, evidencias declaradas y decisiones generadas. |
| `SHA256SUMS.txt` | Todos los demás archivos interiores, ordenados por ruta. |

La estructura `Source/Windows` y `Source/Search` es nueva respecto a `Source/` de 0.2; conserva las referencias relativas entre proyectos. No se presenta como identidad de bytes con el ZIP 0.2. El integrador debe generar un manifest 0.3 nuevo de las fuentes finales; nunca reescribir los hashes originales como si describieran archivos modificados.

## Preparar publicación

`../../scripts/Build-Optimus.ps1` automatiza estos pasos desde Windows con PowerShell y Python. Desde Linux se pueden publicar los tres apphosts sin ejecutarlos:

```sh
dotnet publish src/Optimus.App/Optimus.App.csproj -c Release -r win-x64 --self-contained true -p:EnableWindowsTargeting=true -m:1 -o /ruta/a/publish-win-x64
dotnet publish ../search/src/Optimus.Search/Optimus.Search.csproj -c Release -r win-x64 --self-contained true -p:Version=0.3.3-alpha -m:1 -o /ruta/a/publish-win-x64/Search
dotnet publish scripts/WindowsSmoke/Optimus.Windows.Smoke.csproj -c Release -r win-x64 --self-contained true -p:EnableWindowsTargeting=true -m:1 -o /ruta/a/publish-win-x64/Diagnostics
```

Después importar la ayuda con el host ejecutado desde fuentes (no ejecutar un PE Windows en Linux):

```sh
dotnet run --project ../search/src/Optimus.Search/Optimus.Search.csproj -c Release -- index --input "$PWD/../search/catalog/optimus-help.json" --output /ruta/a/publish-win-x64/Search/index.json
```

Para el perfil predeterminado .NET 10, después copiar `scripts/Test-OptimusWindows.ps1` y `docs/GUIA_0_3_3.md` al raíz de publicación, los archivos del nivel raíz de `docs/third-party/` como `third-party/` (sin el subdirectorio `net11`), `../search/README.md` a `Search/README.md` y los documentos Search `PROTOCOL.md`, `VALIDATION.md`, `AI_GOVERNANCE_REVIEW.md` a `Search/docs/`. Puede incluirse `PILOTO.md` como lista histórica, sin presentarlo como aceptación 0.3. No copiar directorios de perfiles, tokens, catálogos privados, logs, informes QA ni herramientas de compilación.

```sh
python3 tools/release/package_optimus.py --verify-publication /ruta/a/publish-win-x64
```

Esta comprobación independiente valida archivos, apphosts y runtimes sin metadatos ni repositorios. No prueba su ejecución. `BUILD-SHA256SUMS.txt` es el manifest de la publicación PowerShell; tiene nombre distinto del `SHA256SUMS.txt` final para evitar colisiones. `Verify-Optimus.ps1` exige cobertura completa del manifest de publicación y vuelve a ejecutar suites y compilaciones; no lanza el producto Windows.

Para comprobar procedencia con `-SourceCommit`, publica los tres ejecutables con el mismo `-p:SourceRevisionId=<SHA completo>` de un árbol revisado. El diagnóstico exige el SHA en ProductVersion de cada apphost; una cadena en los metadatos de empaquetado no lo demuestra.

## Metadatos

Objeto JSON UTF-8; todas estas cadenas son obligatorias y no vacías. Campos extra se ignoran; no se copia el JSON original.

| Campo | Contenido |
| --- | --- |
| `source_commit` | ID Git hexadecimal completo de 40/64 caracteres para Windows. |
| `search_source_commit` | ID Git completo para Search; puede ser el mismo en el monorepo. |
| `native_tests` | Comandos/resultados nativos realmente ejecutados y límites. |
| `search_tests` | Comandos/resultados del servicio realmente ejecutados y límites. |
| `companion_tests` | Evidencia real del acompañante externo, o estado pendiente explícito. |
| `companion_url` | URL HTTPS del repositorio/referencia externa del acompañante. |
| `plugin_id` | Identificador real si se incluye un plugin; si esta entrega nativa no incluye ninguno, declarar explícitamente `No se incluye plugin de ChatGPT`. Nunca inventar un ID. |
| `validation` | Fecha/plataforma, evidencia, diferencias intencionadas y comprobaciones pendientes. |
| `decisions` | Decisiones de esta entrega. |

El operador debe aportar evidencia verdadera. El empaquetador no comprueba que los comandos declarados se ejecutaran ni que el plugin o la URL existan. No inventar IDs, tests, aceptación Windows ni resultados web. Una fixture no es evidencia general de Internet.

## Rechazos e integridad

- Exige apphosts `Optimus.exe`, `Search/Optimus.SearchHost.exe` y `Diagnostics/Optimus.Windows.Smoke.exe` con firma PE AMD64. Exige DLL, deps.json y runtimeconfig de los tres, coreclr/hostpolicy/System.Private.CoreLib en los tres directorios, PresentationFramework, WebView2 Core y ensamblados ASP.NET/Kestrel. No impone AMD64 a ensamblados administrados AnyCPU.
- Los tres runtimeconfig deben declarar el perfil seleccionado mediante includedFrameworks: exactamente NETCore más WindowsDesktop o ASP.NET Core según el ejecutable. `net10` exige 10.0.14 en los tres componentes y `net11` exige 11.0.0. Rechaza mezclas de parches o versiones, duplicados, frameworks adicionales y framework/frameworks dependientes de runtime instalado. Es una comprobación estructural mínima, no certificación funcional del runtime completo.
- Exige guía, documentación Search y los siete avisos .NET/WPF/WebView2/ASP.NET. Los avisos ASP.NET comprometidos son bytes oficiales v10.0.14; Build y el empaquetador fallan si el host publicado usa otra versión hasta actualizar avisos/procedencia y la validación de versión. Ver [procedencia](../../docs/third-party/ASPNetCore.PROVENANCE.md).
- Solo selecciona nombres Git de ambas fuentes; omite `.git`, `.superpowers`, bin, obj, artifacts, tooling, __pycache__, .pytest_cache, QA y TestResults. En la publicación rechaza esos directorios en vez de omitirlos. No incorpora el gateway externo.
- Rechaza archivos vacíos, symlinks en cualquier componente, traversal, rutas absolutas/incompatibles con Windows, colisiones sin distinción de mayúsculas y entradas binarias que intenten reemplazar documentos generados o Source/.
- Rechaza perfiles y datos de navegador, credenciales, service.token, claves/certificados privados y `.env` (salvo `.env.example` versionado y escaneado). Escanea entradas y metadatos con patrones de secretos UTF-8/UTF-16 sin mostrar coincidencias. Es una barrera adicional; no sustituye revisión humana de privacidad.
- Dos DLL oficiales ASP.NET Core 10.0.14 coinciden con el patrón genérico de nombres secretos. La única excepción exige ruta relativa completa de publicación (sin distinción de mayúsculas) **y** SHA-256 exacto de esta tabla. Proceden del paquete NuGet oficial `microsoft.aspnetcore.app.runtime.win-x64/10.0.14`, bajo `runtimes/win-x64/lib/net10.0/`; la publicación real se comparó byte por byte con el paquete restaurado. No aplica a fuentes, otro directorio, solo el nombre base ni bytes distintos. Conserva los controles de rutas, directorios privados, archivos regulares no vacíos, symlinks y contenido. Una actualización del runtime falla hasta revisar versión, procedencia, avisos y estos hashes; no debe ampliarse el patrón de excepción.

| Ruta de publicación | SHA-256 del DLL oficial 10.0.14 |
| --- | --- |
| `Search/Microsoft.AspNetCore.Authentication.BearerToken.dll` | `8610b42bb97e9df002694aafe2364ecd21810bc2d0652cb0cbf267628d06ce7d` |
| `Search/Microsoft.Extensions.Configuration.UserSecrets.dll` | `9b8e836f6fe0db69b4c5b7bbfab5445e886560099000e625078dfa9ac271f0f1` |

- Verifica CRC, rutas y cobertura/hash completos antes de entregar. Fija fechas, permisos y orden ZIP. Mismos bytes y misma versión Python/zlib producen el mismo ZIP; no promete igualdad entre compresores distintos.

## Pruebas

```sh
python3 -m unittest discover -s tools/release -v
```

Repositorios Git temporales y PE sintéticos no ejecutables ejercitan la CLI real, selección de dos fuentes, rechazo de host/runtime/avisos/documentación ausentes, privacidad, arquitectura, reproducibilidad e integridad. Nunca se ejecutan los PE sintéticos.

Los tests portables de las dos DLL usan payloads sintéticos conocidos y sustituyen los hashes solo dentro del test, llamando a la CLI en el mismo proceso. Verifican aceptación exacta en ambos modos, rechazo al cambiar bytes/rutas, protección de ambas fuentes, archivos privados, symlinks, archivos vacíos y contenido secreto. Otra prueba fija los dos hashes oficiales; la validación de una publicación real usa los bytes y hashes de producción sin sustituciones. No se versionan DLL de prueba.

## Perfil .NET 11 optativo (#2229)

La opción predeterminada sigue siendo `net10`: SDK10.0.403, runtime10.0.14 y
las excepciones DLL existentes. La comprobación de versiones ahora exige el
mismo parche10.0.14 en los tres componentes; ya no acepta una mezcla de parches
NETCore/Desktop con ASP.NET10.0.14. El experimento SDK10.0.404/runtime10.0.15
es un candidato de mantenimiento aparte y requiere su propia revisión.

Para preparar únicamente la publicación autocontenida .NET11, desde Windows
con PowerShell7, ambos SDK instalados y la fuente revisada:

```powershell
./scripts/Build-Optimus.ps1 -RuntimeProfile net11
./scripts/Verify-Optimus.ps1 -RuntimeProfile net11
```

El selector `../search/ci/net11/global.json` fija SDK11.0.100 y desactiva
roll-forward. Las ejecuciones usan ese directorio de trabajo y proyectos por
ruta absoluta; `-p:OptimusUseNet11=true` llega a pruebas, publicaciones e
importación de ayuda. Los tres apphosts fijan `RuntimeFrameworkVersion=11.0.0`
y desactivan la selección del parche más reciente.

`net10` conserva `artifacts/win-x64`; `net11` usa `artifacts/win-x64-net11`.
Build rechaza una salida existente, la conserva y no borra el árbol anterior.
Una ejecución fallida deja su salida parcial para revisión. El verificador
conserva cobertura completa de `BUILD-SHA256SUMS.txt`; ninguna de estas
operaciones instala o ejecuta los apphosts publicados. Los scripts PowerShell
requieren su propia ejecución real, distinta de pruebas Python o compilación
cruzada.

La verificación independiente debe indicar el mismo perfil:

```sh
python3 tools/release/package_optimus.py --verify-publication /ruta/a/publish-win-x64-net11 --runtime-profile net11
```

Para ensamblado manual, copiar los cinco avisos TXT de `docs/third-party/net11/`
al nivel raíz `third-party/` junto con los dos avisos WebView2 existentes. No
sobrescribirlos con avisos .NET10. El packager verifica sus cinco hashes y exige
las dos DLL del runtime con hashes observados. Consultar
[procedencia de .NET11](../../docs/third-party/net11/PROVENANCE.md).
No se admiten listas de hashes del usuario, excepciones por nombre base, unión
de hashes10/11 ni selección automática basada en runtimeconfig no confiable.

La opción `--runtime-profile net11` también está disponible en modo ZIP, con
los mismos controles. Produce `Optimus_Browser_Windows_0.3.3_alpha_net11.zip`
y su checksum, manteniendo el nombre .NET10 y el layout interior existente.
`VALIDACION.md` registra el perfil y la versión realmente verificados. Al recopilar fuentes Search, ambos perfiles excluyen exclusivamente los nueve
archivos revisados del acompañante inactivo en `providers/brave/gateway/`.
El inventario exacto figura en `BRAVE_GATEWAY_SOURCE`. Cada ZIP incluye en
`VALIDACION.md` el número y las rutas realmente omitidas. Un árbol parcial o
una ruta de gateway adicional detiene el empaquetado. Una fuente histórica
sin gateway registra cero omisiones. Los controles de rutas, enlaces y
contenido se aplican también a las nueve entradas. El repositorio conserva
el componente completo y sus pruebas independientes.
El selector11 queda dentro de `Source/Search/ci/net11/` al empaquetar las
fuentes revisadas; no se añade una raíz de fuente arbitraria.

Las pruebas nuevas usan datos sintéticos, sustituyen pins solo dentro de la
prueba y comprueban perfiles explícitos, versiones mezcladas, TFM inválido,
frameworks duplicados/extraños, bytes/rutas fuera de la excepción, privacidad,
avisos exactos y conservación del rechazo Gateway. Los hashes de producción
se contrastan además con avisos versionados y con los filtros de Git para
preservar sus bytes oficiales. Estas pruebas no ejecutan Windows, ni convierten
las 345 comprobaciones históricas en aceptación del candidato actual.
