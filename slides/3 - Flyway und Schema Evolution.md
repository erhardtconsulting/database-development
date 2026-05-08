---
theme: hftm
footer: 'Database Development | Flyway und Schema Evolution'
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Flyway und Schema Evolution</h1>
  <p class="date-author">Block 2, Teil 2 | Database Development | Autor: Simon Erhardt</p>
</div>

---
# Ziel dieses Teils

- verstehen, warum Migrationen in Softwareprojekten nötig sind
- verstehen, warum Datenbankschemata sich kontrolliert entwickeln müssen
- Flyway als Werkzeug für versionierte Migrationen einordnen
- `flyway_schema_history` als Nachweis gelaufener Migrationen verstehen
- Flyway in Spring Boot finden: `pom.xml`, `application.yml`, `db/migration`
- sichere Schemaänderungen planen
- riskante Migrationen im Review erkennen

<!--
Hinweis für Dozenten: Der Block ist bewusst zwischen JPA/Hibernate und Spring Boot platziert. Erst Schema stabilisieren, dann Request-Ablauf betrachten.
-->

---
# Wo stehen wir in Block 2?

Teil 1 hat geklärt:

- warum ORM hilft
- warum JPA/Hibernate im Java-Umfeld genutzt wird
- Entity Mapping
- `TicketEntity`
- `TicketRepository`
- `ddl-auto: validate`
- Flyway als Schema-Quelle

Heute zoomen wir auf die Frage:

> Wie entsteht und verändert sich dieses Schema kontrolliert?

---
# Warum Schema Evolution?

Software bleibt nicht stehen.

- neue Felder
- neue Constraints
- neue Statuswerte
- neue Indizes
- neue fachliche Regeln
- alte Daten bleiben bestehen

Die Datenbank muss sich mitentwickeln, ohne ihren Zustand zu verlieren.

Migrationen machen diese Entwicklung nachvollziehbar:

- als Datei im Projekt
- mit Version und Namen
- in jeder Umgebung gleich
- im Review sichtbar

---
# Typisches Problem

```text
Entwicklerin A hat lokal eine neue Spalte.
Entwickler B nicht.
CI kennt die Spalte nicht.
Produktion enthält alte Daten.
Hibernate erwartet den neuen Stand.
```

Ohne Migrationen wird Schemaänderung schnell Zufall.

---
# Leitfrage

> Wie ändern wir ein Datenbankschema so, dass jede Umgebung denselben nachvollziehbaren Stand erreicht?

- lokal
- Test
- CI
- produktionsnah
- später auch Produktivsysteme

---
# Was Flyway macht

- sucht SQL-Dateien in `db/migration`
- sortiert sie nach Version
- führt neue Migrationen aus
- merkt sich den Stand in einer History-Tabelle
- verhindert stille Abweichungen

Flyway macht Schemaänderungen reviewbar.

---
# Migration-Dateiname

```text
V1__starter_ticket_schema.sql
```

| Teil | Bedeutung |
| --- | --- |
| `V1` | Version |
| `__` | Trennung |
| `starter_ticket_schema` | Beschreibung |
| `.sql` | SQL-Migration |

---
# History-Tabelle

```sql
app_starter.flyway_schema_history
```

Flyway speichert dort:

- welche Version gelaufen ist
- welcher Dateiname ausgeführt wurde
- wann die Migration lief
- ob sie erfolgreich war
- welche Prüfsumme erwartet wird

---
# Spring Boot Integration

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-flyway</artifactId>
</dependency>
```

```xml
<dependency>
    <groupId>org.flywaydb</groupId>
    <artifactId>flyway-database-postgresql</artifactId>
</dependency>
```

---
# `application.yml`

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5433/ticket_system
    username: ticket_user
    password: ticket_user
  flyway:
    default-schema: app_starter
    schemas: app_starter
```

Flyway nutzt dieselbe Datenbankverbindung wie die Anwendung.

---
# Flyway und Hibernate

```yaml
spring:
  jpa:
    hibernate:
      ddl-auto: validate
    properties:
      hibernate:
        default_schema: app_starter
```

- Flyway erstellt und ändert das Schema
- Hibernate validiert danach das Mapping
- Hibernate soll im Kursprojekt nicht heimlich migrieren

---
# Startreihenfolge

```text
Spring Boot startet
    |
DataSource verbindet PostgreSQL
    |
Flyway prüft History
    |
Flyway führt neue Migrationen aus
    |
Hibernate validiert Entities
    |
API kann starten
```

---
# Unveränderliche Migrationen

Bereits gelaufene Migrationen werden nicht nachträglich bearbeitet.

Nicht:

```text
V1 ändern, bis es passt
```

Sondern:

```text
V2__fix_ticket_schema.sql
```

Fehler werden mit neuen Migrationen korrigiert.

---
# Warum nicht V1 ändern?

- andere Datenbanken haben V1 bereits ausgeführt
- Flyway erkennt Prüfsummenabweichungen
- Produktivdaten können nicht einfach neu aufgebaut werden
- Reviews sollen den Weg der Änderung zeigen

Lokales Neuaufsetzen ist eine Ausnahme im Lernkontext, kein Produktionsmuster.

---
# Beispiel: Priorität einführen

Fachliche Anforderung:

> Jedes Ticket soll eine Priorität haben.

Mögliche Werte:

```text
low, normal, high, urgent
```

Die Frage ist nicht nur: Welche Spalte?

Die Frage ist: Wie kommen bestehende Daten sauber dorthin?

---
# Riskanter Schritt

```sql
ALTER TABLE app_starter.tickets
ADD COLUMN priority TEXT NOT NULL;
```

Problem:

- bestehende Tickets haben keinen Wert
- `NOT NULL` kann sofort scheitern
- fachliche Standardregel ist nicht sichtbar

---
# Sicherer Schritt 1

Spalte zuerst ergänzen:

```sql
ALTER TABLE app_starter.tickets
ADD COLUMN priority TEXT;
```

Die Änderung ist additiv.

Bestehende Daten werden noch nicht verletzt.

---
# Sicherer Schritt 2

Bestehende Daten befüllen:

```sql
UPDATE app_starter.tickets
SET priority = 'normal'
WHERE priority IS NULL;
```

Das ist eine Datenmigration.

---
# Sicherer Schritt 3

Regeln aktivieren:

```sql
ALTER TABLE app_starter.tickets
ALTER COLUMN priority SET NOT NULL;

ALTER TABLE app_starter.tickets
ADD CONSTRAINT tickets_priority_check
CHECK (priority IN ('low', 'normal', 'high', 'urgent'));
```

Jetzt schützt PostgreSQL die fachliche Regel.

---
# Review-Fragen

Bei jeder Migration fragen:

- Was passiert mit bestehenden Daten?
- Kann die Anwendung während der Umstellung noch lesen?
- Wird ein Constraint zu früh aktiviert?
- Gehen Daten verloren?
- Ist die Änderung im Review verständlich?

---
# Warnsignale

| Änderung | Risiko |
| --- | --- |
| `ADD COLUMN ... NOT NULL` | alte Zeilen verletzen Regel |
| `DROP COLUMN` | alter Code oder Reports brechen |
| Status nur in Java prüfen | DB akzeptiert falsche Werte |
| `ddl-auto: update` | Schema ändert sich am Review vorbei |
| Migration nachträglich ändern | History passt nicht mehr |

---
# Startermigration

```sql
CREATE TABLE app_starter.tickets (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title TEXT,
    status TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

Absichtlich klein.  
Gut für Mapping. Noch schwach für Datenqualität.

---
# Mini-Auftrag

Arbeite zu zweit:

1. Lies `V1__starter_ticket_schema.sql`.
2. Notiere zwei spätere Schemaänderungen.
3. Zerlege eine Änderung in sichere Schritte.
4. Begründe, warum daraus eine neue `V2` wird.

---
# Migrationsreview

Bewerte diese Idee:

```sql
ALTER TABLE app_starter.tickets
ADD COLUMN sla_due_at TIMESTAMPTZ NOT NULL;
```

Fragen:

- Warum ist das riskant?
- Welche Daten fehlen?
- Wie sähe eine sichere Schrittfolge aus?

---
# Was du nach diesem Teil können sollst

- Flyway als Schema-Evolution-Werkzeug erklären
- Migration-Dateinamen lesen
- `flyway_schema_history` einordnen
- Flyway in Spring Boot finden
- `ddl-auto: validate` begründen
- erklären, warum `V1` nach Ausführung tabu ist
- riskante Migrationen sicherer planen

---
# Nächster Teil in Block 2

## Spring Boot, PostgreSQL und Datenbankzugriff

- Request-Ablauf durch Controller, Service und Repository
- Datenfluss bis zur PostgreSQL-Tabelle
- Flyway-Schema als Grundlage für JPA
- Datenbankregeln als Teil der Anwendung
