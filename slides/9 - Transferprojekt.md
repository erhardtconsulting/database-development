---
marp: true
theme: hftm
footer: 'Database Development Projektarbeit'
paginate: true
class: query-design
style: |
  section.lead .header-box .date-author { padding-top: 25px; }
  section.query-design:not(.lead)::before { content: "STUDIENGANG INFORMATIK · PROJEKTARBEIT"; }
  section.query-design:not(.lead) table { table-layout: auto; margin: 0 0 24px; }
  section.query-design:not(.lead) table th { padding: 0.45em 0.55em; text-align: left; }
  section.query-design:not(.lead) table td { text-align: left; white-space: normal; overflow-wrap: break-word; }
  section.query-design:not(.lead) table th:first-child { width: 34%; }
  section.query-design.comparison table th:first-child { width: 48%; }
  section.query-design.score table th:first-child { width: 86%; }
  section.query-design.score table td:last-child, section.query-design.score table th:last-child { text-align: right; }

---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Database Development<br>Projektarbeit</h1>
  <p class="date-author" style="padding-top: 25px">Projektauftrag | Autor: Simon Erhardt</p>
</div>

<!-- Heute Auftrag vorstellen und auf eigenständige Projektarbeit vorbereiten. Das Auftragsblatt ist die vollständige Referenz. Keine zeitlichen Arbeitsphasen vorgeben. -->

---
# Eine eigene Anwendung entwickeln

Du verbindest dein Wissen aus DB2:

- ein tragfähiges Datenmodell entwerfen
- fachliche Regeln zuverlässig durchsetzen
- passende Datenzugriffe implementieren
- Verhalten testen und Performance untersuchen
- eigene Entscheidungen erklären

**Ergebnis: eine lauffähige Spring-Boot-Anwendung mit PostgreSQL.**

<!-- Transfer auf eine eigene Domäne. Modellierungs- und Implementierungsentscheidungen treffen die Studierenden selbst. -->

---
# Rahmen und Eigenverantwortung

- Einzelarbeit
- 6 Projektlektionen inklusive Einführung
- 2–3 Stunden Hausarbeit
- zusätzlich 3 Lektionen Performance
- 5–10 Minuten individuelle Verteidigung vor der Klasse

**Du teilst deine Arbeit selbst ein.**

Abgabetermine stehen in Moodle. Die Schlusslektion organisiert der Dozent.

<!-- Keine vorgeschriebenen Arbeitsphasen oder Zwischenmeilensteine. Verteidigung zusätzlich zur Projektarbeitszeit. -->

---
# Einen überschaubaren Auftrag formulieren

Wähle ein Thema und definiere **5–7 überprüfbare Fachanforderungen**.

- Welchen Nutzen hat die Anwendung?
- Welche Vorgänge müssen funktionieren?
- Welche Regeln dürfen niemals verletzt werden?
- Welche Auswertungen werden gebraucht?

**Alle vereinbarten Fachanforderungen und T1–T12 sind Pflicht.**

API genügt: kein Frontend, keine Anmeldung, keine externen Dienste nötig.

<!-- Umfang mit dem Dozenten klären. Anforderungen beschreiben Ergebnisse. Tabellen, Endpunkte und Lösungen werden nicht vorgegeben. Zusatzfunktionen ersetzen keine Pflichtanforderungen. -->

---
# Themenideen · Reservationen

| Thema | Fachlicher Kern |
| --- | --- |
| Ferienwohnungen | Aufenthalte buchen und Verfügbarkeit prüfen |
| Kinoreservationen | Plätze vergeben und Auslastung auswerten |
| Carsharing | Fahrzeuge reservieren und Nutzung auswerten |

Die Anforderungen und Abgrenzungen findest du im Auftragsblatt.

<!-- Drei Ideen pro Folie, damit alle Zeilen auch in der Präsentationsansicht vollständig sichtbar bleiben. -->

---
# Themenideen · Weitere Möglichkeiten

| Thema | Fachlicher Kern |
| --- | --- |
| Restaurantreservationen | Tische reservieren und Belegung prüfen |
| Pakettracking | Statusverlauf führen und Sendungen auswerten |
| Fitness-/Kursbuchungen | Teilnahmen buchen und Kapazität prüfen |

Eigene Ideen sind möglich. Das bekannte Ticketsystem ist ausgeschlossen.

<!-- Das Auftragsblatt enthält mögliche Anforderungen und Abgrenzungen. Beispiele sind Inspiration, keine zusätzlichen Pflichtlisten. Bei Zeiträumen und Kapazitäten fachliche Regeln präzisieren lassen, ohne technische Lösungen vorzugeben. -->

---
# Dein Projektsteckbrief → Moodle

Reiche einen Steckbrief als PDF ein:

1. **Thema:** Ausgangslage und Nutzen
2. **Anforderungen:** 5–7 überprüfbare Fachanforderungen
3. **Modellskizze:** Objekte, Beziehungen und Kardinalitäten
4. **Kritische Geschäftsoperation:** Atomarität und Konfliktfall
5. **Auswertungen:** fachliche Fragen an deine Daten

<!-- Moodle ist die Abgabe des Steckbriefs. Das Projekt wird über GitHub abgegeben. Termine werden in Moodle kommuniziert. Die Modellskizze erstellen die Studierenden selbst. -->

---
# Datenmodell und Anwendung · T1–T3

| Pflicht | Was du nachweist |
| --- | --- |
| Eigenes relationales Modell | Mindestens 3 zusammenhängende Tabellen, ER-Diagramm, Schlüssel und Constraints |
| Flyway-Migrationen | Aufbau ab leerer DB und nachfolgende Schemaänderung |
| Spring Boot und JPA | Fachfunktionen, Beziehungen, getrennte API-DTOs |
| Daten verwalten | Erfassen, lesen, ändern, löschen oder deaktivieren |

Begründe deine Entscheidungen. Die API muss vorführbar sein.

<!-- Nicht jede Tabelle braucht vollständiges CRUD. Datentypen und Normalisierung begründen. Bereits angewendete Migrationen bleiben unverändert. Kursgrundstrukturen dürfen mit Herkunftsangabe genutzt werden. -->

---
# Konsistenz unter Fehlern und Konflikten · T4–T5

**Eine zusammengehörende Operation ist atomar.**

Mehrere Schreibzugriffe gelingen gemeinsam oder werden zurückgenommen.

**Gleichzeitige Änderungen bleiben fachlich korrekt.**

Konflikte werden erkannt beziehungsweise verhindert und verständlich behandelt.

Nachweise: Erfolgsfall, Rollback nach Schreibzugriff und zwei unabhängige konkurrierende Zugriffe.

<!-- Eine Validierung vor dem Schreiben belegt keinen Rollback. Zwei normale Aufrufe nacheinander sind kein Konkurrenznachweis. Schutzstrategie selbst wählen und begründen. -->

---
# Gezielte Datenzugriffe · T6–T7

- JPQL-/DTO-Projektion für einen passenden Lesezugriff
- parametrisierte SQL-Auswertung über JDBC
- JOIN und Aggregation mit korrekten Ergebnissen
- eine tatsächlich verwendete Datenbank-View
- Filter, stabile Sortierung und Pagination in der Datenbank

**Eine Auswertung darf mehrere Anforderungen erfüllen.**

<!-- View darf Teil der JDBC-Auswertung sein. Mehrfachzählungen und Fälle ohne zugehörige Datensätze fachlich prüfen. Nicht alle Daten laden und im Anwendungsspeicher paginieren. -->

---
# Verhalten mit PostgreSQL belegen · T8–T9

**Automatisierte Integrationstests**

Geschäftsregeln, Rollback, konkurrierende Änderungen und Abfrageergebnisse gegen echtes PostgreSQL prüfen.

**Reproduzierbare grosse Datenmenge**

Mindestens **100'000 Datensätze** in einer relevanten Vorgangstabelle samt zugehörigen Daten erzeugen.

Kleine Testfälle und grosse Performance-Daten dienen unterschiedlichen Nachweisen.

<!-- Testcontainers ist möglich. Mocks oder Ersatzdatenbank allein genügen nicht. Grosse Datenbestände müssen nicht bei jedem fachlichen Test erstellt werden. Synthetische Daten und dokumentierte Verteilung verwenden. -->

---
<!-- _class: query-design comparison -->
# Performance untersuchen · T10–T11

| Datenbankabfrage | ORM-Lesezugriff |
| --- | --- |
| Relevante Query auswählen | Beziehungen und Datenbedarf prüfen |
| EXPLAIN ANALYZE auswerten | SQL-Log oder Abfrageanzahl untersuchen |
| Index begründen und umsetzen | N+1 und unnötige Datenladung prüfen |
| Vorher und nachher vergleichen | Ladeentscheidung belegen |

Gleiche Bedingungen, wiederholte Messungen, nachvollziehbare Erklärung.

**Kein vorgeschriebener Beschleunigungsfaktor.**

<!-- Hier Nachweise vorstellen; Performance folgt im Unterricht. Datenbankmessung vom Anwendungscache trennen. Auch keine Verbesserung oder kein N+1-Problem belegen und erklären. Ausgangszustand reproduzierbar halten. -->

---
# Cache und Aktualität · T12

Entscheide und begründe:

- Welche Ergebnisse werden gecacht?
- Welche Parameter bestimmen den Cache-Schlüssel?
- Was geschieht bei einer relevanten Datenänderung?

Zeige **ersten Zugriff**, **Cache-Treffer** und **Zugriff nach Änderung**.

**Die Daten müssen deiner fachlichen Aktualitätsregel entsprechen.**

<!-- Eine Annotation allein genügt nicht. Wirkung und Aktualisierungs- oder Invalidierungsstrategie nachweisen. Kein bestimmter Cache-Anbieter ist vorgeschrieben. -->

---
# Projektabgabe → GitHub

Dein Repository enthält:

- Quellcode, Migrationen und Testdatenerzeugung
- automatisierte Tests und API-Beispielaufrufe
- README mit Startanleitung, ER-Diagramm und Entscheidungen
- zugeordnete Nachweise für Fachanforderungen und T1–T12
- Performance-Messungen und Hilfsmitteldeklaration

**Zugriffseinladung an simon.erhardt@hftm.ch**

Zugriff sicherstellen; Abgabestand im README mit Git-Tag kennzeichnen.

<!-- Steckbrief über Moodle, Projekt über GitHub. Keine echten Zugangsdaten einchecken. Der Dozent muss die Abgabe öffnen und reproduzieren können. -->

---
<!-- _class: query-design score -->
# Bewertung · Anwendung und Datenbank

| Bereich | Punkte |
| --- | ---: |
| Fachfunktionen, JPA und API | 15 |
| Datenmodell, Constraints und Migrationen | 15 |
| Transaktionen und Nebenläufigkeit | 15 |
| Query Design, JDBC, View und Pagination | 15 |

**60 von insgesamt 100 Punkten**

<!-- Teilkriterien und Bewertungsabstufungen stehen im Auftragsblatt. Die restlichen 40 Punkte folgen auf der nächsten Folie. -->

---
<!-- _class: query-design score -->
# Bewertung · Qualität und Verteidigung

| Bereich | Punkte |
| --- | ---: |
| Performance, Index und ORM-Ladeverhalten | 15 |
| Integrationstests und Reproduzierbarkeit | 10 |
| Cache und Aktualität | 5 |
| Individuelle Verteidigung | 10 |

**40 von insgesamt 100 Punkten**

<!-- Teilkriterien stehen im Auftragsblatt. Abstufungen: 0, 25, 50, 75 oder 100 Prozent je Teilkriterium. Korrektheit, Vollständigkeit und Nachweise zählen. Zusatzfeatures ersetzen keine Pflichtanforderungen. -->

---
# Verteidigung

**Zeitrahmen: 5–10 Minuten insgesamt**

- **Präsentation: maximal 5 Minuten**
- **Rückfragen: maximal 5 Minuten**

- Zeige deine vorbereitete Anwendung kurz und verständlich.
- Begründe eine wichtige Datenbankentscheidung mit einem Nachweis.
- Beantworte eine fachliche Rückfrage selbstständig.

Bewertung: Demonstration **3**, Begründung **4**, Rückfrage **3 Punkte**.

Die Organisation übernimmt der Dozent.

<!-- Keinen zusätzlichen Foliensatz verlangen. Anwendung und Nachweise genügen. Individuelle Verteidigung ohne KI-Unterstützung während der Befragung. -->

---
# KI: HFTM-Richtlinie beachten

KI-Unterstützung ist im Rahmen der Richtlinie zulässig.
Du prüfst die Ergebnisse und verantwortest deine Arbeit.

Zur Abgabe gehören:

- Eigenständigkeitserklärung
- Hilfsmittelverzeichnis
- Prompt-Verzeichnis und nachvollziehbare Kennzeichnung

Keine vertraulichen oder personenbezogenen Daten in KI-Tools eingeben.

[HFTM: KI an der hftm einsetzen · Version 1.1, 02.02.2026](https://www.hftm.ch/sites/default/files/media/documents/KI_Richtlinie_Studierende_de.pdf)

<!-- Quelle: HFTM, KI an der hftm einsetzen (Studierende), Version 1.1, 02.02.2026, Kapitel 1–3. https://www.hftm.ch/sites/default/files/media/documents/KI_Richtlinie_Studierende_de.pdf
Unreflektierte Übernahme ist unzulässig. Bei keinem KI-Einsatz dies ausdrücklich festhalten. KI-Ausgaben sind keine fachlichen Belege. Einzelheiten im Auftragsblatt und der verbindlichen Richtlinie. -->

---
# Vorbereitung auf deinen Auftrag

Lies das Auftragsblatt und entwirf deinen Projektsteckbrief.

Prüfe deine Idee:

- Sind die Fachanforderungen klein genug und überprüfbar?
- Ermöglicht das Thema alle technischen Pflichtnachweise?
- Welche Geschäftsregel ist bei Fehlern oder Konflikten kritisch?
- Welche Auswertung eignet sich für die Performanceanalyse?

**Kläre offene Fragen und den Umfang mit dem Dozenten.**

<!-- Keine Zeiteinteilung vorgeben. Die Studierenden organisieren die Bearbeitung selbst. Auftrag, Anforderungen, Abgabewege und Bewertung sollen nach der Einführung klar sein. -->
