---
theme: hftm
footer: 'Database Development | Wiederholung und Standortbestimmung'
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Database Development</h1>
  <p class="date-author">Block 1 | Wiederholung und Standortbestimmung | Autor: Simon Erhardt</p>
</div>

---
# Worum geht es in Database Development?

- Datenbanken als Teil professioneller Softwareentwicklung
- PostgreSQL als relationales Referenzsystem
- Spring Boot als konkrete Lernumgebung
- Hibernate/JPA und Spring Data JPA für ORM und Repositories
- Flyway für kontrollierte Schemaänderungen
- Transaktionen, Query Design, Performance und Tests

<!--
Hinweis für Dozenten: Den Kurs bewusst nicht als Spring-Boot-Kurs verkaufen. Spring Boot ist die Werkstatt, Datenbankentwicklung ist das Thema.
-->

---
# Anschluss an Relational Databases

- Relational Databases: Datenbanken bedienen und verstehen
  - SQL, Joins, Aggregation
  - Modellierung und Normalisierung
  - ACID und Transaktionen
  - Benutzerverwaltung und erster ORM-Blick

- Database Development: Datenbankentscheidungen in Anwendungscode übersetzen
  - Service-Layer, Repository-Layer, Migrationen
  - ORM vs. direktes SQL
  - Performance und Testbarkeit

---
# Leitfrage

> Wie entwickle ich mit PostgreSQL, Spring Boot, Hibernate/JPA und Flyway eine robuste, wartbare und performante datenbankgestützte Anwendung?

<!--
Kurze Aktivierung: Die Studierenden sammeln lassen, welche Wörter in der Leitfrage sie schon sicher erklären können.
-->

---
# Leitfallstudie

## Internes Ticket-System

- Mitarbeitende erstellen Support-Tickets
- Teams übernehmen Zuständigkeiten
- Tickets haben Status, Priorität, Kommentare und Ereignisse
- Labels kategorisieren Tickets
- Reporting zeigt Auslastung und Engpässe

---
# Warum ein Ticket-System?

- Für Softwareentwickler intuitiv verständlich
- Genug Beziehungen für sinnvolles Schema Design
- Echte Transaktionsfälle
- Gute Beispiele für ORM-Probleme
- Kleine und mittlere Reporting Queries
- Geeignet für Flyway-Migrationen

---
# Schemaüberblick

```text
teams 1:n users
teams 1:n tickets
users 1:n tickets      als Ersteller
users 0:n tickets      als Verantwortliche
tickets 1:n comments
tickets 1:n events
tickets n:m labels     via ticket_labels
```

<!--
Hinweis: Hier nicht jedes Feld erklären. Ziel ist, die Struktur lesen zu können.
-->

---
# Tabellen im Überblick

| Tabelle | Zweck |
| --- | --- |
| `users` | Mitarbeitende, Supporter, Admins |
| `teams` | Zuständigkeiten |
| `tickets` | Support-Fälle |
| `ticket_comments` | Verlauf und Kommunikation |
| `ticket_events` | Status- und Prioritätsänderungen |
| `labels` | Kategorien |
| `ticket_labels` | n:m-Zuordnung |

---
# Aktivierung: Beziehungstypen

Ordne zu:

- Ein Team hat viele Tickets
- Ein Ticket hat viele Kommentare
- Ein Ticket kann viele Labels haben
- Ein Label kann vielen Tickets zugeordnet sein
- Ein Ticket hat genau einen Ersteller
- Ein Ticket kann noch keinen Verantwortlichen haben

<!--
Kurz in Zweiergruppen beantworten lassen. Danach im Plenum n:m und optionale Beziehung betonen.
-->

---
# Beispielquery

```sql
SELECT
    t.id,
    t.title,
    t.status,
    t.priority,
    team.name AS team_name,
    assignee.display_name AS assigned_to
FROM tickets t
JOIN teams team ON team.id = t.team_id
LEFT JOIN users assignee ON assignee.id = t.assigned_to_id
WHERE t.status NOT IN ('resolved', 'closed')
ORDER BY t.priority DESC, t.created_at;
```

---
# Warum `LEFT JOIN`?

- Nicht jedes Ticket ist bereits zugewiesen
- `assigned_to_id` darf `NULL` sein
- `INNER JOIN` würde solche Tickets ausblenden
- Fachlich wichtig: offene, nicht zugewiesene Tickets sind oft besonders relevant

---
# Aggregation als Reporting-Basis

```sql
SELECT
    team.name AS team_name,
    t.status,
    COUNT(*) AS ticket_count
FROM tickets t
JOIN teams team ON team.id = t.team_id
GROUP BY team.name, t.status
ORDER BY team.name, t.status;
```

- Reporting ist nicht nur Datenbankthema
- API, DTO und Query Design hängen daran

---
# Wissen aus Relational Databases, das jetzt zählt

- `JOIN` und `LEFT JOIN` sicher unterscheiden
- `GROUP BY` und `HAVING` korrekt einsetzen
- Fremdschlüssel und n:m-Tabellen lesen
- Constraints als Schutz der Daten verstehen
- Transaktionen fachlich begründen
- ORM nicht als Ersatz für SQL-Verständnis sehen

---
# Diagnoseaufgabe

Du bearbeitest eine kompakte Standortbestimmung:

1. Schema lesen
2. fehlerhafte Query korrigieren
3. Aggregation formulieren
4. Modellierungsentscheid begründen
5. Constraint erklären
6. Transaktion skizzieren
7. ORM- oder SQL-Entscheidung treffen

<!--
Betonen: Das ist keine Prüfungssituation. Es geht um Orientierung für die kommenden Blöcke.
-->

---
# Typische Stolperstellen

- fehlende Join-Bedingung
- `INNER JOIN` bei optionaler Beziehung
- Aggregatfunktion ohne passendes `GROUP BY`
- Status als freier Text ohne Constraint
- Transaktion nur technisch statt fachlich gedacht
- ORM als "SQL muss ich nicht mehr verstehen" interpretiert

---
# Transaktionsfall

Beim Erstellen eines Tickets sollen gemeinsam gespeichert werden:

1. Ticket
2. erster Kommentar
3. Event `created`

Wenn ein Schritt fehlschlägt:

```text
Rollback: kein halb erstelltes Ticket
```

---
# Brücke zum Service-Layer

```java
@Transactional
public TicketDto createTicket(CreateTicketRequest request) {
    // Ticket speichern
    // ersten Kommentar speichern
    // Event schreiben
}
```

- Annotation ist Technik
- Transaktionsgrenze ist fachliche Entscheidung
- Service-Layer wird im dritten Teil von Block 2 ausführlich wichtig

---
# ORM vs. direktes SQL

| Anforderung | Möglicher Zugriff |
| --- | --- |
| Ticket per ID laden | Repository Method |
| Offene Tickets eines Teams | Repository Method oder JPQL |
| Reporting pro Team und Status | native SQL oder Projektion |
| Tickets mit Kommentaren | gezielte Fetch-Strategie |

---
# Flyway-Ausblick

- Schemaänderungen sind Teil der Softwareentwicklung
- Migrationen machen Änderungen nachvollziehbar
- Bestehende Daten müssen mitgedacht werden
- Constraints werden nicht "irgendwann" ergänzt, sondern geplant

---
# Was du aus Block 1 mitnehmen sollst

- Relational Databases ist Fundament, nicht Vergangenheit
- Das Ticket-System ist unsere gemeinsame Sprache
- Datenbankentscheidungen tauchen später im Code wieder auf
- Gute Entwickler begründen Schema, Query und Transaktion
- Ab Block 2 wird daraus ein JPA/Hibernate-Setup im Spring-Boot-Projekt

---
# Nächster Block

## Hibernate/JPA Grundlagen

- `pom.xml` und `application.yml`
- Entity Mapping
- Repository-Grundidee
- Flyway und Hibernate trennen
- Entity, DTO und Mapper unterscheiden

<!--
Abschlussfrage: Welche Entscheidung aus der Diagnoseaufgabe würdest du später im Code sichtbar machen?
-->
