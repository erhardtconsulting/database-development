# Schema Design im Ticket-System

In dieser Aufgabe analysierst du, wie das Ticket-System nach Block 3 um fachliche Schemaentscheidungen erweitert wird. Der Schwerpunkt liegt auf Constraints, fachlichen Schlüsseln, Audit-Feldern, Soft Deletes und der Trennung von Schema, Entity, DTO und API.

## Ziel

Du kannst begründen, welche Regeln PostgreSQL schützen soll, welche Regeln in den Service gehören und warum API-Modelle nicht automatisch identisch mit Tabellen sind.

## Vorbereitung

Arbeite im normalen Fall mit dem Stand, den du bis Block 3 aufgebaut hast.

Falls du mitten in Block 4 einsteigst, erzeuge zuerst einen Arbeitsstand:

```bash
cd db-2-app
./course-state create block-4-start ../work/db-2-app-block-4
cd ../work/db-2-app-block-4
```

Falls du die Lösung lesen möchtest:

```bash
cd db-2-app
./course-state create block-4-complete ../work/db-2-app-block-4-loesung
cd ../work/db-2-app-block-4-loesung
```

## Aufgabe 1: Ausgangsschema reviewen

Lies im Startzustand die Migrationen:

```text
src/main/resources/db/migration/V1__starter_ticket_schema.sql
src/main/resources/db/migration/V2__enforce_ticket_rules.sql
src/main/resources/db/migration/V3__add_ticket_workflow_tables.sql
```

Beantworte:

- Welche Regeln schützt PostgreSQL bereits?
- Welche Regeln schützt der Service aus Block 3?
- Welche Informationen fehlen noch für fachliche Wiedererkennung, Priorisierung oder Nachvollziehbarkeit?
- Welche Änderung würdest du nicht in `V1` eintragen, und warum?

## Aufgabe 2: Fachliche Referenz beurteilen

Im Lösungsstand ergänzt `V4__improve_ticket_schema_design.sql` eine Spalte `external_reference`.

Beantworte:

- Warum ist `id` trotzdem weiterhin nötig?
- Warum ist `external_reference` kein Ersatz für den Primärschlüssel?
- Warum darf `external_reference` im Lösungsstand `NULL` sein?
- Warum ist ein `UNIQUE` Constraint trotzdem sinnvoll?
- Was wäre schwieriger, wenn gelöschte Tickets dieselbe externe Referenz freigeben müssten?

## Aufgabe 3: Priorität als Constraint lesen

Lies in `V4__improve_ticket_schema_design.sql` die Schritte rund um `priority`.

Beantworte:

- Warum wird die Spalte zuerst angelegt und erst danach auf `NOT NULL` gesetzt?
- Warum erhalten bestehende Tickets den Wert `normal`?
- Welche Werte erlaubt der `CHECK` Constraint?
- Welche Alternative wäre möglich, wenn Prioritäten später Namen, Farben oder Sortierreihenfolge brauchen?

## Aufgabe 4: Audit-Felder einordnen

Vergleiche in `TicketEntity.java` die Felder:

```text
createdAt
updatedAt
deletedAt
```

Beantworte:

- Welche Information liefert jedes Feld?
- Warum ist `createdAt` nicht dasselbe wie `updatedAt`?
- Wo wird `updatedAt` im Lösungsstand aktualisiert?
- Welche zusätzlichen Audit-Felder wären in einem produktiven System denkbar?

## Aufgabe 5: Soft Delete kritisch prüfen

Lies in `TicketService.java` die Methode:

```text
deleteTicket(Long id)
```

Beantworte:

- Wird die Zeile physisch gelöscht?
- Welche Spalte ändert sich?
- Warum müssen Listenabfragen gelöschte Tickets ausfiltern?
- Welche Fehler entstehen, wenn eine Query den Filter vergisst?
- Wann wäre ein Statuswert oder eine Archiv-Tabelle möglicherweise besser?

## Aufgabe 6: Schema, Entity, DTO und API trennen

Vergleiche:

```text
V4__improve_ticket_schema_design.sql
TicketEntity.java
CreateTicketRequest.java
TicketResponse.java
TicketMapper.java
```

Erstelle eine kleine Tabelle:

| Feld | Schema | Entity | Request | Response | Bemerkung |
| --- | --- | --- | --- | --- | --- |
| `deleted_at` |  |  |  |  |  |
| `external_reference` |  |  |  |  |  |
| `updated_at` |  |  |  |  |  |
| `initialComment` |  |  |  |  |  |

Begründe danach:

- Warum erscheint `initialComment` nicht als Spalte in `tickets`?
- Warum erscheint `deletedAt` nicht in der API-Antwort?
- Warum ist es gefährlich, Entities direkt als API-Antworten zu verwenden?

## Aufgabe 7: Test als Spezifikation lesen

Lies:

```text
src/test/java/ch/hftm/db2/ticketsystem/ticket/TicketSchemaDesignTestcontainersIntegrationTest.java
```

Beantworte:

- Welche Schemaentscheidung prüft der Test zur doppelten `externalReference`?
- Welche Schema- oder Serviceentscheidung prüft der Soft-Delete-Test?
- Warum braucht dieser Test eine echte PostgreSQL-Datenbank?
- Welche zusätzliche Regel würdest du testen?

## Aufgabe 8: Kurzes Schema Review formulieren

Schreibe eine Review-Notiz mit fünf Punkten zum Block-4-Lösungsstand.

Nutze diese Satzanfänge:

- "Diese Regel gehört in PostgreSQL, weil ..."
- "Diese Regel gehört in den Service, weil ..."
- "Diese Spalte gehört nicht automatisch in die API, weil ..."
- "Bei Soft Deletes müssen wir aufpassen, dass ..."
- "Für Block 5 ist wichtig, dass Queries ..."

## Kontrolle

Im Lösungsstand sollten diese Befehle erfolgreich laufen:

```bash
./mvnw test
./mvnw -Pguided-gaps test
./mvnw -Ptestcontainers test
```

Wenn keine Docker- oder Podman-Umgebung verfügbar ist, kann der letzte Befehl lokal nicht ausgeführt werden. Die schnellen Checkpoints prüfst du mit:

```bash
./course-state validate --skip-slow
```
