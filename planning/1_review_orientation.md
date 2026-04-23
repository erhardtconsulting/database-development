# Unterrichtsplanung: Block 1 - Wiederholung und Standortbestimmung

## Rahmen

- **Kurs**: Database Development
- **Block**: 1 von 9
- **Umfang**: 3 Lektionen zu je 45 Minuten
- **Leitfallstudie**: Ticket-System für internen Support
- **Fokus**: Relevantes Vorwissen aus **Relational Databases** aktivieren und auf datenbankgestützte Softwareentwicklung ausrichten

## Lernziele

Die Studierenden können nach Block 1:

- ein kleines relationales Schema lesen und zentrale Beziehungen erklären.
- SQL-Abfragen mit Joins, Aggregation und Filtern nachvollziehen und einfache Fehler korrigieren.
- Normalisierungs-, Constraint- und Transaktionsentscheidungen für eine Anwendung begründen.
- ORM, JPA/Hibernate und direktes SQL als unterschiedliche Zugriffsebenen einordnen.
- erklären, warum Flyway, `@Transactional` und Query Design in den kommenden Blöcken wichtig werden.

## Moodle-Übersicht

### Administratives

- Einstieg in das Folgemodul `Database Development`
- Einordnung der Leistungsnachweise: Prüfung und Arbeit
- Hinweis: Block 1 ist Standortbestimmung, keine Wiederholung von **Relational Databases** von Grund auf

### Stofferarbeitung und Vertiefung

- Mini-Fallstudie Ticket-System
- Wiederholung SQL, Joins, Aggregation und Constraints
- Normalisierung und Beziehungstypen im Anwendungskontext
- ACID, Transaktionen und Isolation als Grundlage für Service-Logik
- ORM-Grundidee, JPA/Hibernate und Flyway als Brücke zu den nächsten Blöcken

### Einstiegstext für Moodle

In diesem Block aktivierst du das wichtigste Vorwissen aus **Relational Databases** und wendest es auf eine neue Fallstudie an: ein internes Ticket-System für Supportprozesse. Dabei geht es nicht darum, relationale Datenbanken nochmals von vorne zu lernen. Entscheidend ist, dass du erkennst, welche Datenbankgrundlagen du in einer Spring-Boot-Anwendung wirklich brauchst: sauberes Schema Design, sichere Queries, sinnvolle Transaktionsgrenzen und ein bewusstes Verhältnis zwischen ORM und SQL.

## Überblick

### Lektion 1

- Einstieg in **Database Development** und Fallstudie: 10 Min
- Schema lesen und Beziehungen erklären: 15 Min
- SQL-Aktivierung mit Live-Beispielen: 15 Min
- Reflexion: Was wird in Anwendungscode schwierig?: 5 Min

### Lektion 2

- Diagnoseaufgabe erklären: 5 Min
- Einzel- oder Partnerarbeit: 30 Min
- Zwischensammlung typischer Stolperstellen: 10 Min

### Lektion 3

- Besprechung Diagnoseaufgabe: 20 Min
- Lückenklärung und Mini-Inputs: 15 Min
- Brücke zu Spring Boot, JPA und Flyway: 10 Min

## Detaillierter Plan

### Lektion 1: Von Relational Databases zu Database Development

#### Einstieg und Zielbild (10 Min)

- Kurzer Rückblick: **Relational Databases** behandelte Datenbanken aus Sicht von SQL, Modellierung und Grundlagen.
- Neues Zielbild: In **Database Development** wird die Datenbank Teil einer Softwarearchitektur.
- Leitfrage an die Klasse: "Welche Datenbankentscheidung kann später im Anwendungscode teuer werden?"

#### Ticket-System als gemeinsame Fallstudie (15 Min)

- Schema an der Tafel oder in den Folien vorstellen:
  - `users`, `teams`, `tickets`
  - `ticket_comments`, `ticket_events`
  - `labels`, `ticket_labels`
- Beziehungstypen gemeinsam bestimmen:
  - Team zu Ticket als 1:n
  - Ticket zu Kommentar als 1:n
  - Ticket zu Label als n:m
- Didaktischer Schwerpunkt: Die Studierenden sollen nicht alle Details auswendig lernen, sondern die fachliche Struktur lesen können.

#### SQL-Aktivierung (15 Min)

- Live oder gemeinsam lesen:
  - offene Tickets mit Team und verantwortlicher Person
  - Anzahl Tickets pro Team und Status
  - Tickets mit mehreren Labels
- Jeweils kurz fragen:
  - Wo braucht es `JOIN`?
  - Wo braucht es `LEFT JOIN`?
  - Warum steht ein Feld in `GROUP BY`?
  - Welche Spalten wären typische Filter in einer API?

#### Abschluss (5 Min)

- Kurze Sammlung: Was ist reine Datenbanklogik, was wird später Anwendungscode?
- Ausblick auf Diagnoseaufgabe.

### Lektion 2: Diagnoseaufgabe

#### Auftrag klären (5 Min)

- Arbeitsblatt verteilen oder im LMS öffnen.
- Erwartung: keine perfekte Prüfungssituation, sondern Standortbestimmung.
- Bearbeitung in Einzelarbeit oder zu zweit.

#### Arbeitsphase (30 Min)

Die Studierenden bearbeiten:

- SQL-Fehler in einer Join- und Aggregationsquery erkennen.
- Modellierungsentscheidung zu `ticket_labels` begründen.
- Constraint-Vorschlag für Status, Priorität oder Pflichtfelder formulieren.
- Transaktion für Ticket-Erstellung mit Kommentar und Event skizzieren.
- ORM-Entscheidung diskutieren: Repository Method, JPQL oder natives SQL?

Der Dozent sammelt typische Beobachtungen:

- fehlende Join-Bedingungen
- falsche Aggregation
- `INNER JOIN` statt `LEFT JOIN`
- Transaktionen zu klein oder zu gross gedacht
- ORM als Ersatz für Datenbankverständnis missverstanden

#### Zwischensammlung (10 Min)

- Drei bis fünf häufige Stolperstellen anonym sammeln.
- Noch nicht vollständig lösen, sondern für Lektion 3 markieren.

### Lektion 3: Besprechung und Brücke

#### Diagnoseaufgabe besprechen (20 Min)

- SQL-Aufgaben zuerst, weil sie konkret überprüfbar sind.
- Danach Modellierung und Constraints, weil dort mehrere gute Lösungen möglich sein können.
- Transaktionsskizze gemeinsam als Ablauf formulieren:
  - Ticket speichern
  - ersten Kommentar speichern
  - Event schreiben
  - bei Fehler alles zurückrollen

#### Lückenklärung (15 Min)

- Mini-Inputs je nach Bedarf:
  - Unterschied `JOIN` und `LEFT JOIN`
  - `WHERE` vs. `HAVING`
  - Fremdschlüssel und n:m-Tabellen
  - ACID als Schutz fachlicher Abläufe
  - DCL nur kurz: Rechte sind wichtig, aber in **Database Development** nicht der Schwerpunkt

#### Brücke zu Block 2 (10 Min)

- Vorschau:
  - HTTP Request trifft Controller.
  - Service legt Transaktionsgrenze fest.
  - Repository greift auf PostgreSQL zu.
  - JPA/Hibernate erzeugt oder verarbeitet SQL.
  - Flyway hält Schemaänderungen versioniert.
- Abschlussfrage: "Welche Entscheidung aus der Diagnoseaufgabe würdest du im Code sichtbar machen?"

## Materialien

- Folien: `slides/1 - Wiederholung und Standortbestimmung.md`
- Lehrbuch: `docs/1_review_orientation/`
- Arbeitsblatt: `exercises/1_review_orientation/1 - Standortbestimmung.md`
- Datenbank: `postgres/sql/ticket_system/`

## Hinweise für den Unterricht

- Block 1 soll nicht zu lange bei **Relational Databases** bleiben. Jede Wiederholung wird mit Anwendungscode verknüpft.
- Starke Studierende können Zusatzfragen zu Indexen, N+1 oder DTO-Projektionen erhalten.
- Schwächere Studierende profitieren davon, zuerst das Schema mit eigenen Worten zu erklären.
- Bei Zeitdruck die DCL-Wiederholung auf einen Satz reduzieren: Rechte bleiben wichtig, werden aber in **Database Development** nicht vertieft.
