# Hibernate/JPA Grundlagen

In dieser Übung analysierst du das Projekt [`db-2-app`](https://github.com/erhardtconsulting/database-development-app) wie ein Setup-Review. Du änderst keinen Code. Ziel ist, dass du am Ende erklären kannst, warum ein ORM eingesetzt wird und welche Dateien nötig sind, damit JPA/Hibernate in einem Spring-Boot-Projekt mit PostgreSQL funktioniert.

## Ziel

Du kannst die JPA/Hibernate-Einrichtung eines Spring-Boot-Projekts prüfen und die wichtigsten Projektstellen begründen: ORM-Grundidee, Dependencies, Datenbankverbindung, Flyway-Migration, Entity Mapping, Repository, Service und Mapper.

## Vorbereitung

Öffne das Projekt `db-2-app` und suche diese Dateien:

- `pom.xml`
- `src/main/resources/application.yml`
- `src/main/resources/db/migration/V1__starter_ticket_schema.sql`
- `src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketEntity.java`
- `src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketRepository.java`
- `src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketService.java`
- `src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketMapper.java`

## Aufgabe 1: Warum ORM?

Beantworte zuerst ohne Code:

- Welches Problem entsteht, wenn Java-Code mit relationalen Tabellen arbeitet?
- Welche Arbeit übernimmt ein ORM bei einfachen CRUD-Fällen?
- Warum ersetzt ein ORM dein SQL- und Datenbankverständnis nicht?
- Warum ist es sinnvoll, dass JPA die Konzepte standardisiert und Hibernate sie konkret ausführt?

Formuliere danach einen Satz:

```text
Ein ORM hilft in der Entwicklung, weil ...
```

## Aufgabe 2: Dependencies finden

Lies `pom.xml`.

Notiere:

- Welche Dependency aktiviert Spring Data JPA und Hibernate?
- Welche Dependency ist für PostgreSQL nötig?
- Welche Dependency aktiviert Flyway?
- Warum reicht JPA allein nicht aus, um mit PostgreSQL zu sprechen?

Formuliere danach einen Satz:

```text
In diesem Projekt aktiviert ... das ORM, ... verbindet Java mit PostgreSQL, und ... erstellt das Schema.
```

## Aufgabe 3: `application.yml` prüfen

Lies `application.yml`.

Fülle die Tabelle aus:

| Einstellung | Wert im Projekt | Bedeutung |
| --- | --- | --- |
| `spring.datasource.url` |  |  |
| `spring.datasource.username` |  |  |
| `spring.datasource.password` |  |  |
| `spring.flyway.default-schema` |  |  |
| `spring.jpa.hibernate.ddl-auto` |  |  |
| `spring.jpa.properties.hibernate.default_schema` |  |  |
| `spring.jpa.open-in-view` |  |  |

Beantworte anschliessend:

- Welche Datenbank wird verwendet?
- Welches Schema nutzt das Starterprojekt?
- Warum müssen Flyway-Schema und Hibernate-Default-Schema zusammenpassen?
- Warum ist `ddl-auto: validate` im Kursprojekt sinnvoller als automatische Schema-Erzeugung?

## Aufgabe 4: Migration und Entity vergleichen

Vergleiche `V1__starter_ticket_schema.sql` mit `TicketEntity.java`.

Ordne zu:

| PostgreSQL | Java/JPA |
| --- | --- |
| `app_starter.tickets` |  |
| `id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY` |  |
| `title TEXT` |  |
| `status TEXT` |  |
| `created_at TIMESTAMPTZ DEFAULT now()` |  |

Beantworte:

- Welche Annotation verbindet die Klasse mit der Tabelle?
- Welche Annotation markiert den Primärschlüssel?
- Warum passt `GenerationType.IDENTITY` zur SQL-Spalte `id`?
- Warum ist `createdAt` im Mapping `insertable = false, updatable = false`?

## Aufgabe 5: Repository einordnen

Lies `TicketRepository.java`.

Beantworte:

- Welche Entity verwaltet dieses Repository?
- Welchen Typ hat der Primärschlüssel?
- Welche CRUD-Methoden bekommst du durch `JpaRepository`, ohne sie selbst zu schreiben?
- Was bedeutet die Methode `findByStatusOrderByCreatedAtDesc(String status)` fachlich?

Schreibe die Methode als sinngemässe SQL-Abfrage:

```sql
SELECT ...
FROM ...
WHERE ...
ORDER BY ...;
```

## Aufgabe 6: Service und Mapper verfolgen

Lies `TicketService.java` und `TicketMapper.java`.

Beantworte:

- Wo wird entschieden, ob alle Tickets oder nur Tickets mit einem bestimmten Status gelesen werden?
- Welche Methode speichert ein neues Ticket?
- Wo wird aus einem Request eine Entity?
- Wo wird aus einer Entity eine Response?
- Warum sollten API-DTOs und JPA-Entities getrennt bleiben?

## Aufgabe 7: Setup-Review formulieren

Schreibe ein kurzes Review für das Projekt. Nutze diese Satzanfänge:

```text
JPA/Hibernate ist eingerichtet, weil ...
Ein ORM ist in diesem Projekt sinnvoll, weil ...
PostgreSQL ist angebunden, weil ...
Flyway und Hibernate sind getrennt, weil ...
Die Entity passt zur Tabelle, weil ...
Das Repository ist für einfache Abfragen geeignet, weil ...
Eine Grenze dieses Setups ist ...
```

## Reflexion

Erkläre in drei bis fünf Sätzen:

Warum ersetzt JPA/Hibernate dein SQL- und Datenbankverständnis nicht, obwohl du weniger SQL von Hand schreiben musst?
