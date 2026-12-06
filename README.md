# Gemeinsames Informationsmodell

## Einleitung

Dieses Repository dient der zentralen Definition, Dokumentation und Verwaltung des gewerkübergreifenden Informationsmodells des Verbundprojekt WiSe 26/27. Ziel ist es, eine einheitliche Sprache sowie ein gemeinsames Verständnis der innerhalb des Gesamtsystems verwendeten Informationen, Datenstrukturen und Schnittstellen zu schaffen.

Das Informationsmodell bildet die Grundlage für die Kommunikation zwischen den einzelnen Systemkomponenten und ermöglicht deren weitgehend unabhängige Entwicklung. Hierzu werden Informationsobjekte, Attribute, Datentypen, Wertebereiche, Einheiten und Schnittstellen in standardisierten, maschinenlesbaren Formaten beschrieben.

Das Repository dient dabei als **Single Source of Truth (SSOT)**. Änderungen an gemeinsam genutzten Datenstrukturen und Schnittstellen sollen zentral vorgenommen, zwischen den beteiligten Gewerken abgestimmt und versioniert werden.

Durch die maschinenlesbare Beschreibung mittels JSON Schema und AsyncAPI soll perspektivisch eine automatisierte Ableitung von Datenbankstrukturen, Kommunikationsschnittstellen, Software-Datenmodellen, Dokumentationen und Benutzeroberflächen ermöglicht werden. Dadurch sollen redundante Definitionen, Inkonsistenzen und der Aufwand bei zukünftigen Änderungen minimiert werden.

## Ziele

- Schaffung einer einheitlichen, gewerkübergreifenden Terminologie.
- Definition verbindlicher Informationsstrukturen und Schnittstellenverträge.
- Sicherstellung der Interoperabilität zwischen den Systemkomponenten.
- Reduzierung von Abhängigkeiten zwischen den Gewerken.
- Zentrale Verwaltung und nachvollziehbare Versionierung von Änderungen.
- Automatisierte Ableitung technischer Artefakte.
- Sicherstellung der Erweiterbarkeit und Wartbarkeit des Gesamtsystems.

## Repository-Struktur

| Verzeichnis / Datei | Beschreibung |
|---|---|
| `schemas/` | Definition der Informationsobjekte und Datenstrukturen mittels JSON Schema. |
| `schnittstellen/` | Beschreibung der Kommunikationsschnittstellen, MQTT-Topics und Nachrichtenstrukturen mittels AsyncAPI sowie Einbindung externer Standards wie VDA 5050. |
| `mappings/` | Abbildung des Informationsmodells auf Datenbanken, Benutzeroberflächen und weitere Systemkomponenten sowie Definition der Datenhoheit. |
| `beispiele/` | Beispielhafte Datensätze und Nachrichten zur Veranschaulichung und für Schnittstellentests. |
| `generatoren/` | Werkzeuge zur automatisierten Ableitung technischer Artefakte aus dem Informationsmodell. |
| `diagramme/` | Grafische Darstellungen des Informationsmodells und seiner Schnittstellen. |
| `migrationen/` | Definition von Änderungen bestehender Datenbankstrukturen. |
| `tests/` | Automatisierte Validierungs-, Kompatibilitäts- und Schnittstellentests. |
| `generiert/` | Automatisch aus dem Informationsmodell erzeugte Artefakte. |
| `dokumentation/` | Weiterführende Dokumentationen, Begriffserklärungen und Modellierungsrichtlinien. |
| `CHANGELOG.md` | Dokumentation der Änderungen zwischen den veröffentlichten Versionen. |
| `README.md` | Allgemeine Beschreibung und Anleitung zur Verwendung des Repositorys. |

## Verwendung des Repositorys

### 1. Verwendung bestehender Definitionen

Vor der Implementierung neuer Systemkomponenten oder Schnittstellen ist zu prüfen, ob die benötigten Informationsobjekte und Datenstrukturen bereits im Repository definiert sind.

Bestehende Definitionen sind wiederzuverwenden. Eigenständige, vom gemeinsamen Informationsmodell abweichende Definitionen sind zu vermeiden.

Die JSON-Schemas definieren die zulässigen Datenstrukturen, während die Schnittstellenbeschreibungen die Rahmenbedingungen des Informationsaustauschs festlegen.

### 2. Erweiterung und Änderung des Informationsmodells

Sind neue Informationsobjekte, Attribute oder Schnittstellen erforderlich, ist folgender Ablauf vorgesehen:

1. Einen separaten Git-Branch für die geplante Änderung erstellen.
2. Bestehende Modelldefinitionen erweitern oder neue Definitionen hinzufügen.
3. Zugehörige Beschreibungen, Beispielnachrichten und gegebenenfalls Mappings ergänzen.
4. Die Gültigkeit und Kompatibilität der Änderungen überprüfen.
5. Einen Pull Request zur Abstimmung mit den betroffenen Gewerken erstellen.
6. Die Änderungen nach gemeinsamer Freigabe in den Hauptbranch übernehmen.
7. Die Änderung im Changelog dokumentieren und gegebenenfalls eine neue Version veröffentlichen.

### 3. Grundsätze der Modellpflege

Bei der Erstellung und Änderung des Informationsmodells sind folgende Grundsätze einzuhalten:

- Jedes Informationsobjekt und Attribut muss eine eindeutige Bedeutung besitzen.
- Datentypen, Einheiten, Wertebereiche und Pflichtattribute sind explizit zu definieren.
- Bereits vorhandene Definitionen sind nach Möglichkeit zu referenzieren, anstatt sie zu duplizieren.
- Für gemeinsam genutzte Informationen ist die Datenhoheit eindeutig festzulegen.
- Änderungen sollen möglichst abwärtskompatibel erfolgen.
- Inkompatible Änderungen sind ausdrücklich zu kennzeichnen und mit den betroffenen Gewerken abzustimmen.
- Externe Standards und deren Nachrichtenstrukturen dürfen nicht eigenständig verändert werden.
- Automatisch generierte Artefakte dürfen nicht manuell verändert werden. Änderungen sind an den zugrunde liegenden Modelldefinitionen vorzunehmen.

### 4. Generierung und Übernahme technischer Artefakte

Nach der Freigabe einer Änderung sollen die entsprechenden technischen Artefakte aus dem Informationsmodell neu generiert und den beteiligten Gewerken bereitgestellt werden.

Hierzu können insbesondere Datenmodelle, Datenbankdefinitionen, MQTT-Konfigurationen, Schnittstellendokumentationen und grafische Darstellungen gehören.

Änderungen an bestehenden Datenbanken sind mittels geprüfter Migrationen durchzuführen. Die Übernahme neuer Schnittstellenversionen in die einzelnen Systemkomponenten erfolgt in Abstimmung mit den verantwortlichen Gewerken.

## Entwicklungsstand

Das Informationsmodell und die zugehörige Werkzeugkette werden im Laufe des Projekts kontinuierlich erweitert. Die beschriebenen Automatisierungsmechanismen stellen teilweise einen angestrebten Zielzustand dar und werden bedarfsgerecht implementiert.