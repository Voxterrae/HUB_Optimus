# HUB_Optimus kennenlernen

**Deutsche Lesefassung der am 14. November 2026 redaktionell freigegebenen Einführung (#2187).** Die Quellen wurden am 14. November 2026 geprüft. Die Übersetzung wurde mit KI-Unterstützung erstellt und ist noch nicht fachsprachlich geprüft. Die Originaldokumente behalten ihre Geltung und ihren jeweiligen Status.

## Was ist HUB_Optimus?

HUB_Optimus ist die technologische Basisplattform, die **Benjamin Gerrit Hoff** geschaffen hat und leitet. Auf dieser Grundlage entwickelt er **Systeme, Werkzeuge und vernetzte Ökosysteme**. Sie sollen dabei helfen, Informationen zu ordnen, Entscheidungen auf Belege zu stützen und die Verantwortung beim Menschen zu belassen.

Im Mittelpunkt steht eine praktische Frage: **Was wissen wir, worauf stützen wir uns, was müssen wir noch prüfen und wer entscheidet über den nächsten Schritt?** Die Werkzeuge helfen, Teile dieser Arbeit vorzubereiten und zu überprüfen. Einige Komponenten sind bereits als Prototyp nutzbar. Andere müssen noch integriert, mit Anwendern getestet oder für den Einsatz freigegeben werden. Der Katalog macht diese Unterschiede sichtbar.

## Ein Beispiel aus dem Alltag

Du bekommst einen Text und möchtest ihn für einen Kollegen verständlich aufbereiten. Im öffentlichen Operator kannst du den Text einfügen und daraus einen strukturierten Entwurf erstellen. Anschließend prüfst du Aussagen und Quellenangaben, hältst offene Fragen fest und kannst das Ergebnis für eine menschliche Entscheidung sichern.

Der öffentliche Operator verarbeitet eingefügten Text. Wenn du eine URL als Referenz angibst, ruft er deren Inhalt nicht ab, prüft ihn nicht und bestätigt ihn nicht. Andere Bausteine wie Search, ein Browser oder ein Verwaltungsconnector haben eigene Aufgaben und Voraussetzungen. Ob alle Komponenten im Zusammenspiel zuverlässig funktionieren, muss noch geprüft und abgenommen werden.

## Wie sich das Projekt entwickelt hat

Die öffentliche Projektgeschichte beginnt am **12. Dezember 2025** mit ersten Überlegungen zu Frieden, Diplomatie und Stabilität. Fragen nach Anreizen, Überprüfbarkeit und Verantwortung sind geblieben. Hinzu kamen Werkzeuge, mit denen sich Quellen ordnen, Vorgänge vorbereiten, Unterlagen suchen und technische Arbeit überprüfen lassen.

| Dokumentierter Meilenstein | Bedeutung | Beleg |
| --- | --- | --- |
| Dezember 2025 | Erster Eintrag und Archiv der frühen Erkundungsphase | [Erster Commit](https://github.com/Voxterrae/HUB_Optimus/commit/c7dd0f6da3a97fe52ad2ce025f87842d4ca6e9ac), [Archiv](../../legacy/v0_exploratory/) |
| Juni 2026 | Statische Website und Operator kommen hinzu | [Website](https://github.com/Voxterrae/HUB_Optimus/commit/70bc1f61d0316608133b6db6ec235fd1d1b5312c), [Operator](https://github.com/Voxterrae/HUB_Optimus/commit/b19a316cbd4603541bbd4829446987e08a9ce2ba) |
| September 2026 | Visuelle Erkundung der Architektur und des daraus abgeleiteten Wissens | [Project Intelligence](https://github.com/Voxterrae/HUB_Optimus/commit/c7d08b78d38148ffc6f84b9f2dd8541149d224ff) |
| Oktober 2026 | Quellcode des Windows-Browsers und des Webpiloten | [Windows](https://github.com/Voxterrae/HUB_Optimus/commit/4002b849d0c2614627fc876b89bce8e21556d3a9), [Web](../../products/browser/web/README.md) |
| November 2026 | Katalog, Suche und öffentliches Verzeichnis eigener Entwicklungen und Beiträge | [Katalog](../../products/README.md), [Verzeichnis](CONTRIBUTIONS_REGISTER.md) |

Diese Daten belegen Dokumentations- oder Codeänderungen. Sie geben weder an, ab wann ein Dienst öffentlich nutzbar war, noch belegen sie die Produktionsreife der Komponenten. Das historische Archiv bleibt eine nicht maßgebliche Quelle.

## Was du damit tun kannst

- **Kennenlernen:** Lies diese Einführung, den [Komponentenkatalog](../../products/README.md) und die [Übersicht der Beiträge zum Ökosystem](ECOSYSTEM_CONTRIBUTIONS.md).
- **Ausprobieren:** Beginne mit einem öffentlichen oder frei erfundenen Beispiel im [Operator](https://huboptimus.dev/operator/?lang=de#product_intake). Die [Übersicht der Pilotprojekte](CAPABILITIES_AND_PILOTS.md) erklärt, worauf du beim Ergebnis achten solltest und was vor einem regelmäßigen Einsatz noch geprüft werden muss.
- **Mitwirken:** Lies den [Leitfaden für Beiträge](../../CONTRIBUTING.md). Bereite einen klar abgegrenzten Beitrag vor, etwa einen Anwendungsfall, einen reproduzierbaren Fehler oder einen kleinen Verbesserungsvorschlag, und verlinke seine Quellen. Im Verzeichnis bleiben Urheberschaft, Status und KI-Unterstützung erkennbar. Ein Vorschlag ist noch keine übernommene Änderung.

## Welche Regeln gelten?

Die Projektdokumente beantworten unterschiedliche Fragen. Hier findest du eine kurze Einordnung und jeweils den Link zum Original.

| Frage | Einordnung | Original |
| --- | --- | --- |
| Wer trägt die Verantwortung? | Benjamin Gerrit Hoff hat HUB_Optimus gegründet und aufgebaut. Das Projekt gehört ihm, und er trifft die endgültige Entscheidung. Mitwirkung oder Codebeiträge übertragen keine Kontrolle. Rechte und Urheberschaft Dritter bleiben gewahrt. | [Charta zu Eigentum und Entscheidungsbefugnissen](../governance/FOUNDER_OWNERSHIP_AND_AUTHORITY.md), [Identitätsmanifest](../../config/governance/owner_identity.v1.json) |
| Welche Grundsätze leiten die Arbeit? | Die Chartas und der Kernel definieren Grundsätze und Grenzen für Bewertung und Überprüfung. Die Präambel zur Entscheidungsbefugnis gehört zum Kontext und ist zusammen mit dem vollständigen Text zu lesen. | [Governance-Charta](../governance/CHARTER.md), [Kernel](../governance/KERNEL.md) |
| Was besagt die Charta des Simulationskerns? | Sie beschreibt Grundsätze und Einschränkungen. Der Text ist kein Nachweis dafür, dass der Prototyp alle Mechanismen automatisch umsetzt. | [Charta des Simulationskerns](../../KERNEL_CHARTER.md), [englische Fassung](../../KERNEL_CHARTER_EN.md), [Laufzeitvertrag](../architecture/runtime_contract.md) |
| Was gilt, wenn sich zwei Seiten widersprechen? | Das hängt von der Frage ab: Entscheidungsbefugnis, Stand auf GitHub, ausführbares Verhalten oder Sprachfassung. Erläuterungen und Zusammenfassungen sind abgeleitete Ansichten. | [Rangfolge der Quellen](../context/SOURCE_OF_TRUTH.md) |

Im Manifest steht weiterhin `RATIFICATION_PROPOSED`. Die Registrierung eines physischen Schlüssels steht noch aus. Weder die Veröffentlichung dieser Seite noch ein Benutzerkonto oder ein von GitHub verifizierter Commit ändern diesen Status. Sie ersetzen auch keine unabhängige Signatur mit einem physischen Schlüssel.

## Sprachen und Zugang

Für die Methodik v1 ist die spanische Fassung maßgeblich; für andere Bereiche gelten die jeweiligen Sprachregeln. Oberflächen und Dokumente sind unterschiedlich weit übersetzt. Ein Sprachschalter bedeutet nicht, dass die gesamte Dokumentation in der gewählten Sprache vorliegt.

Die Leseansicht nennt die tatsächliche Sprache, weist auf offene Prüfungen hin und zeigt bei einer fehlenden Übersetzung das Original. Private Dokumente und Kundendaten gehören nicht zur öffentlichen Sammlung. Siehe die [Sprachregeln](../context/STATUS.md) und das [Verzeichnis zum Stand der Übersetzungen](../i18n/maturity.v1.json).

## Der erste freigegebene Pilot

Der Einstieg über Operator soll mit einer Person und einem klar abgegrenzten Beispiel einen vollständigen Ablauf zeigen. Der [Leitfaden zum ersten Pilotprojekt](OPERATOR_FIRST_PILOT.md) beschreibt die Schritte und Prüfpunkte. Halte fest, was funktioniert, was korrigiert werden musste und welche Voraussetzungen für den regelmäßigen Einsatz noch fehlen. So lässt sich das System auf Grundlage überprüfbarer Ergebnisse ausbauen, ohne menschliche Entscheidung und Verantwortung aus der Hand zu geben.
