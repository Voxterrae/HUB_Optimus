# Operator auf einem frischen Linux-System testen

Dieser Test zu [#2258](https://github.com/Voxterrae/HUB_Optimus/issues/2258) prüft
den ersten lokalen Backend-Start in einem neuen Ubuntu-24.04-Container. Er
verändert weder den laufenden Server noch die lokale Arbeitskopie.

## Ausführen

Voraussetzungen sind Linux x86_64, Git, Bash und Rootless Podman. Als normaler
Benutzer in einem neuen Verzeichnis ausführen. Docker Hub, Ubuntu-Paketquellen,
GitHub und PyPI müssen erreichbar sein.

```bash
git clone --single-branch --branch test/2258-operator-fresh-linux \
  https://github.com/Voxterrae/HUB_Optimus.git hub-2258
cd hub-2258
git rev-parse HEAD
bash ops/ec2/test-fresh-linux.sh
```

Der Test lädt den angezeigten Commit direkt von GitHub. Lokale Änderungen
werden nicht übernommen. Es werden keine Hostverzeichnisse eingebunden, keine
Ports veröffentlicht und keine Zugangsdaten benötigt. Der Container wird am
Ende entfernt.

## Erwartetes Ergebnis

Die letzte Zeile unterscheidet zwei Ergebnisse.

- `PASS fresh Linux release <SHA>` bestätigt den Start ohne übersprungene Tests.
- `DEPLOY_OK <SHA> | PARTIAL TEST COVERAGE | skipped=N` bestätigt den Start
  mit eingeschränkter Testabdeckung. Ohne PowerShell oder privilegierte
  Testumgebung können einzelne Prüfungen entfallen. Sie zählen nicht als bestanden.

Fehler oder verbliebene Prozesse blockieren die Freigabe. Die beiden
Statusdateien müssen übereinstimmen. Geprüft werden außerdem
`/health`, die geladene und konfigurierte Revision unter `/status`, eine
echte Analyse mit `run_id` sowie der unveränderte Quellbaum nach dem Start.

Bitte den SHA, die Zahlen zu `validation_*` und die letzte Zeile zurückmelden.
Bei einem Fehler reichen der erste fehlgeschlagene Schritt und die zugehörige
Fehlermeldung. Keine Zugangsdaten oder kompletten Protokolle veröffentlichen.

## Hinweise zur manuellen Wiederholung

- Vor dem Tool-Checkout `umask 0022` setzen. Die Verzeichnisse
  `/opt/hub-optimus` und `shared` müssen vor dem Lock existieren, dem
  ausführenden Benutzer gehören und gegen Gruppen- und Fremdschreibzugriff
  geschützt sein. Die Testumgebung legt beide nur auf einem leeren Host an.
- Der Test verwendet den Benutzer `ubuntu`, CPython 3.12 unter
  `/usr/bin/python3`, venv, Git, curl, sudo, CA-Zertifikate, Node.js und jq.
  Der erste Aufruf erfolgt über `hub-ops.sh deploy <SHA>` aus einem separaten
  Tool-Checkout. Der Betriebs-Preflight setzt bereits eine aktive Installation voraus.
- Der Deployment-Checkout braucht die Historie des gewählten Commits und zwei
  zusätzliche Git-Objekte. Ein lokaler Spiegel muss beide Commits liefern können.
  Der Test verwendet dafür das öffentliche Original.
  - `53b7a841e028592ca81fb43d04d15a2b017bbd78`
  - `b8a940d1201cc00465909aa8be9dd77163389c95`
- Das Deployment installiert `hub-api`. Für die Analyse kopiert der Test
  `hub-core.sh` aus derselben geprüften Version nach `shared/bin/hub-core`.
  Manuelle pytest- und py_compile-Läufe gehören in eine separate Kopie.

Der Test startet die API direkt auf Loopback. Die systemd-Unit, NGINX, TLS,
Redis, Entra/OIDC, das öffentliche Frontend und ein AWS-Rollout bleiben separat.
Die Sperre für den Betrieb in [#1831](https://github.com/Voxterrae/HUB_Optimus/issues/1831)
bleibt bestehen.
