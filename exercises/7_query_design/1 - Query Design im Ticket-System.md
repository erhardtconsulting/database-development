# Query Design im Ticket-System

In dieser Aufgabe triffst und prüfst du Entscheidungen für Datenzugriffe im Ticket-System. Du vergleichst eine Repository Method, eine JPQL-Projektion und eine native SQL-Reporting-Query. Dabei zählt nicht, möglichst viel SQL zu schreiben. Entscheidend ist, ob die Query die API-Anforderung klar und vollständig erfüllt.

## Ziel

Du kannst für eine Leseanforderung eine passende Query-Form begründen, gezielte DTOs erkennen und typische Fehler bei Soft Deletes sowie Aggregationen finden.

## Vorbereitung

Arbeite normalerweise auf deinem Stand nach Block 4 weiter. Wenn du mitten in Block 5 einsteigst, erzeuge eine Arbeitskopie:

```bash
cd db-2-app
./course-state create block-5-start ../work/db-2-app-block-5
cd ../work/db-2-app-block-5
```

Wenn du die vollständige Lösung prüfen möchtest:

```bash
cd db-2-app
./course-state create block-5-complete ../work/db-2-app-block-5-loesung
cd ../work/db-2-app-block-5-loesung
```

## Aufgabe 1: Query-Form entscheiden

Ordne jeder Anforderung eine erste passende Query-Form zu. Begründe deine Wahl jeweils mit einem Satz zu Lesbarkeit und Schema-Nähe.

| Anforderung | Wahl | Begründung |
| --- | --- | --- |
| Alle aktiven Tickets mit Status `open`, neueste zuerst |  |  |
| Eine Ticketliste mit nur ID, Titel, Status, Priorität und Erstellzeitpunkt; Status ist optional |  |  |
| Aktive Tickets und Kommentaranzahl pro Status und Priorität |  |  |
| Tickets eines Teams mit verantwortlicher Person aus der PostgreSQL-Fallstudie |  |  |
| Tickets mit mehr als einem Label |  |  |

Wähle aus: Repository Method, JPQL mit DTO-Projektion, native SQL. Mehrere Varianten können technisch funktionieren. Beschreibe deshalb auch, warum deine Wahl für diesen Fall die klarste ist.

## Aufgabe 2: Bestehende Repository Method lesen

Lies im Block-5-Startzustand:

```text
src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketRepository.java
src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketService.java
```

Untersuche diese Methode:

```java
findByStatusAndDeletedAtIsNullOrderByCreatedAtDesc(String status)
```

Beantworte:

- Welche Bedingung drückt jeder Teil des Namens aus?
- Welcher HTTP-Aufruf verwendet diese Methode?
- Warum gehört `DeletedAtIsNull` zur fachlichen Anforderung und nicht nur zur technischen Umsetzung?
- Ab wann wäre der Methodenname für dich nicht mehr die klarste Wahl?

## Aufgabe 3: JPQL-Übersicht umsetzen oder reviewen

Ergänze im Startzustand eine schlanke Ticketübersicht. Im Lösungsstand findest du die vollständige Variante.

Der Endpunkt lautet:

```http
GET /api/tickets/overview?status=open
```

Er soll nur diese Felder liefern:

| Feld | Warum braucht die Liste es? |
| --- | --- |
| `id` | Identifikation und Link zur Detailansicht |
| `title` | Wiedererkennung |
| `status` | Arbeitsstand |
| `priority` | Priorisierung |
| `createdAt` | Sortierung und zeitliche Einordnung |

Arbeite in diesen Schritten:

1. Erstelle `TicketListItemResponse` als unveränderliches Response-DTO.
2. Ergänze im Repository eine JPQL-Query mit Constructor-Projektion.
3. Filtere immer `deletedAt IS NULL`.
4. Mache den Statusfilter optional und normalisiere einen vorhandenen Wert im Service.
5. Ergänze Controller und Service.

Prüffragen:

- Warum stehen in JPQL `TicketEntity` und `createdAt`, aber nicht `app_starter.tickets` und `created_at`?
- Warum ist eine ganze `TicketEntity` für diese Liste ein zu breiter Vertrag?
- Was passiert, wenn die Reihenfolge im `new TicketListItemResponse(...)` nicht zum Konstruktor passt?

## Aufgabe 4: Native Reporting-Query lesen

Lies im Lösungsstand `TicketRepository.java` und erkläre diese Struktur mit eigenen Worten:

```sql
SELECT
    t.status AS status,
    t.priority AS priority,
    COUNT(DISTINCT t.id) AS "ticketCount",
    COUNT(c.id) AS "commentCount"
FROM app_starter.tickets t
LEFT JOIN app_starter.ticket_comments c ON c.ticket_id = t.id
WHERE t.deleted_at IS NULL
GROUP BY t.status, t.priority
ORDER BY t.status, t.priority;
```

Beantworte:

- Warum braucht diese Query `GROUP BY`?
- Warum bleibt ein Ticket ohne Kommentar dank `LEFT JOIN` im Report?
- Warum wäre `COUNT(t.id)` bei mehreren Kommentaren pro Ticket falsch?
- Welche Bedeutung haben die Aliase `ticketCount` und `commentCount` für die Interface-Projektion?
- Warum wird die interne SQL-Projektion im Service nochmals in ein Response-DTO übersetzt?

Rufe den Endpoint im Lösungsstand auf:

```http
GET /api/tickets/reports/status-priority
```

## Aufgabe 5: SQL-Fallstudie fachlich lesen

Öffne die vorhandenen Diagnosequeries:

```text
db-2/postgres/sql/ticket_system/2-diagnostic-queries.sql
```

Untersuche besonders:

- offene Tickets mit Team und verantwortlicher Person,
- Ticket-Anzahl pro Team und Status,
- Tickets mit mehreren Labels.

Erstelle für jede Query eine kurze Review-Notiz:

| Query | Welche Tabellen verbindet sie? | Welche fachliche Frage beantwortet sie? | Repository Method, JPQL oder native SQL als erste Wahl? |
| --- | --- | --- | --- |
| Team und verantwortliche Person |  |  |  |
| Anzahl pro Team und Status |  |  |  |
| mehrere Labels |  |  |  |

## Aufgabe 6: Fehler im Query Review finden

Beurteile diese Skizzen. Formuliere jeweils den Fehler und eine konkrete Verbesserung.

```java
@Query("SELECT t FROM TicketEntity t WHERE t.status = :status")
List<TicketEntity> findTickets(String status);
```

```sql
SELECT t.status, t.priority, COUNT(t.id) AS ticket_count
FROM app_starter.tickets t
LEFT JOIN app_starter.ticket_comments c ON c.ticket_id = t.id
GROUP BY t.status, t.priority;
```

```java
List<TicketEntity>
    findByStatusAndPriorityAndCreatedAtAfterAndDeletedAtIsNullOrderByPriorityDescCreatedAtDesc(...);
```

Prüfe besonders:

- Soft Delete
- zu breite Rückgabewerte
- Mehrfachzählungen durch Joins
- Lesbarkeit eines überlangen Methodennamens

## Aufgabe 7: Tests als Spezifikation lesen

Lies im Lösungsstand:

```text
src/test/java/ch/hftm/db2/ticketsystem/ticket/TicketQueryDesignServiceTest.java
src/test/java/ch/hftm/db2/ticketsystem/ticket/TicketQueryDesignTestcontainersIntegrationTest.java
```

Beantworte:

- Welche Service-Entscheidung prüft der Unit-Test für den optionalen Status?
- Weshalb braucht die Reporting-Query zusätzlich einen Test mit echtem PostgreSQL?
- Wie beweist der Test, dass ein Ticket mit zwei Kommentaren nicht zweimal als Ticket gezählt wird?
- Welche zusätzliche Randbedingung würdest du für eine spätere Query ergänzen?

## Kontrolle

Im Lösungsstand sollen diese Befehle erfolgreich laufen:

```bash
./mvnw test
./mvnw -Pguided-gaps test
./mvnw -Ptestcontainers test
```

Wenn lokal keine Docker- oder Podman-Umgebung verfügbar ist, kann der letzte Befehl nicht ausgeführt werden. Die schnelle Checkpoint-Prüfung funktioniert so:

```bash
./course-state validate --skip-slow
```

Schreibe zum Abschluss einen Entscheidungssatz für jede Form:

- «Ich wähle eine Repository Method, weil ...»
- «Ich wähle JPQL mit DTO-Projektion, weil ...»
- «Ich wähle native SQL, weil ...»
