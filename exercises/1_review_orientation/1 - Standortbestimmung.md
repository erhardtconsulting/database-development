# Standortbestimmung: Ticket-System

## Ausgangslage

Du arbeitest in einem Team, das ein internes Ticket-System weiterentwickeln soll. Die Datenbank enthält unter anderem:

- `users`: Mitarbeitende, Supporter und Admins
- `teams`: Support-Teams
- `tickets`: Support-Fälle
- `ticket_comments`: Kommentare und interne Notizen
- `ticket_events`: Verlauf von Status-, Prioritäts- und Zuweisungsänderungen
- `labels` und `ticket_labels`: Kategorien für Tickets

Ziel dieser Aufgabe ist nicht, alles perfekt zu lösen. Du sollst sichtbar machen, welche Grundlagen aus **Relational Databases** sicher sitzen und wo du für **Database Development** noch nachschärfen solltest.

## Aufgabe 1: Schema verstehen

Beantworte kurz:

1. Welche Beziehung besteht zwischen `teams` und `tickets`?
2. Warum braucht es für Labels die Tabelle `ticket_labels`?
3. Warum ist `assigned_to_id` in `tickets` optional?
4. Welche Tabellen müssten gemeinsam betrachtet werden, wenn eine API alle offenen Tickets mit Team, Verantwortlichem und Labels anzeigen soll?

## Aufgabe 2: Fehlerhafte Query korrigieren

Die folgende Query soll alle offenen Tickets mit Team und verantwortlicher Person anzeigen. Sie enthält fachliche oder technische Schwächen.

```sql
SELECT
    t.id,
    t.title,
    team.name,
    assignee.display_name
FROM tickets t
JOIN teams team
JOIN users assignee ON assignee.id = t.assigned_to_id
WHERE t.status = 'open' OR t.status = 'in_progress';
```

Korrigiere die Query. Achte besonders auf:

- vollständige Join-Bedingungen
- Tickets ohne verantwortliche Person
- lesbare Statusfilterung

## Aufgabe 3: Aggregation

Formuliere eine Query, die pro Team zählt, wie viele Tickets je Status vorhanden sind.

Erwartete Spalten:

- Teamname
- Status
- Anzahl Tickets

Zusatzfrage: Wann wäre hier `HAVING` statt `WHERE` sinnvoll?

## Aufgabe 4: Modellierungsentscheid begründen

Ein Kollege schlägt vor, die Labels direkt als Textfeld in `tickets` zu speichern:

```text
labels = 'datenbank,dringend'
```

Begründe, warum die vorhandene n:m-Struktur mit `labels` und `ticket_labels` für das Modul besser geeignet ist.

## Aufgabe 5: Constraint-Entscheid

Wähle einen sinnvollen Constraint aus dem Schema und erkläre:

1. Welches Problem verhindert der Constraint?
2. Warum sollte diese Regel in der Datenbank liegen und nicht nur im Anwendungscode?

Mögliche Beispiele:

- `status IN (...)`
- `priority IN (...)`
- `email UNIQUE`
- Fremdschlüssel auf `team_id`
- `resolved_at IS NULL OR status IN (...)`

## Aufgabe 6: Transaktion skizzieren

Beim Erstellen eines Tickets soll die Anwendung drei Dinge speichern:

1. den Ticket-Datensatz
2. den ersten Kommentar
3. ein Event `created`

Skizziere, warum diese drei Schritte in eine gemeinsame Transaktion gehören. Beschreibe auch, was passieren soll, wenn Schritt 2 fehlschlägt.

## Aufgabe 7: ORM oder SQL?

Ordne die folgenden Anforderungen einer passenden Zugriffstechnik zu. Begründe jeweils kurz.

- Ein Ticket anhand der ID laden
- Alle offenen Tickets eines Teams laden
- Eine Reporting-Abfrage mit Anzahl Tickets pro Team, Status und Priorität erstellen
- Tickets mit Kommentaren laden, ohne unnötig viele Einzelabfragen auszulösen

Mögliche Zugriffstechniken:

- Spring Data Repository Method
- JPQL
- native SQL Query
- gezielte DTO-Projektion

## Reflexion

Notiere zum Schluss:

- Ein Thema aus **Relational Databases**, das du für **Database Development** sicher beherrschst.
- Ein Thema, das du in den nächsten Blöcken bewusst beobachten willst.
