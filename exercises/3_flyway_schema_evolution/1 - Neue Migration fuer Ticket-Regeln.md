# Neue Migration für Ticket-Regeln

In dieser Aufgabe übst du den Kern von Flyway: Eine bereits gelaufene Migration wird nicht nachträglich repariert. Fehler oder fehlende Regeln werden mit einer neuen Migration korrigiert.

## Ziel

Du kannst eine schwache Startmigration analysieren, eine neue Migration planen und begründen, welche Ticket-Regeln PostgreSQL selbst erzwingen soll.

## Vorbereitung

Öffne im Projekt `db-2-app` diese Dateien:

- `src/main/resources/db/migration/V1__starter_ticket_schema.sql`
- `src/test/java/ch/hftm/db2/ticketsystem/ticket/DatabaseEngineeringGapTest.java`

## Aufgabe 1: `V1` analysieren

Lies `V1__starter_ticket_schema.sql`.

Beantworte:

- Welche Tabelle wird erstellt?
- Welche Spalten können aktuell `NULL` sein?
- Welche Statuswerte würde PostgreSQL aktuell akzeptieren?
- Welche Startdaten werden eingefügt?

## Aufgabe 2: Warum nicht `V1` ändern?

Erkläre in drei bis fünf Sätzen:

- Was speichert Flyway in `flyway_schema_history`?
- Warum ist eine nachträgliche Änderung an einer bereits gelaufenen Migration riskant?
- Warum ist eine neue Migration in einem Team besser nachvollziehbar?

## Aufgabe 3: `V2` entwerfen

Erstelle im Starterprojekt eine neue Datei:

```text
src/main/resources/db/migration/V2__enforce_ticket_rules.sql
```

Die Migration soll mindestens diese Regeln einführen:

- `title` ist ein Pflichtfeld.
- `status` ist ein Pflichtfeld.
- `status` erlaubt nur definierte Werte, zum Beispiel `open`, `waiting`, `closed`.

Denke zuerst in Schritten:

1. Gibt es bestehende Daten, die vor dem Constraint bereinigt werden müssen?
2. Welche `ALTER TABLE`-Anweisungen brauchst du?
3. Wie heisst der `CHECK` Constraint verständlich?

## Aufgabe 4: Guided-Gap-Test ausführen

Führe im Projekt `db-2-app` aus:

```bash
./mvnw -Pguided-gaps test
```

Wenn der Test rot bleibt, lies die Fehlermeldung als Review-Hinweis. Passe nicht `V1` an, sondern verbessere deine neue `V2`-Migration.

## Reflexion

Beantworte kurz:

- Welche der Regeln gehören zwingend in PostgreSQL?
- Welche Regeln könnten zusätzlich im Controller oder Service geprüft werden?
- Warum ist beides zusammen stärker als nur Java-Validierung?
