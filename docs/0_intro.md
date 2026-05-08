# Database Development

Willkommen zu **Database Development**, dem Folgemodul zu **Relational Databases**.

In **Relational Databases** hast du relationale Datenbanken aus Sicht von SQL, Modellierung, Normalisierung, Transaktionen und ersten ORM-Konzepten kennengelernt. In **Database Development** verschiebt sich die Perspektive: Die Datenbank ist nicht mehr nur ein System, das du bedienst. Sie wird Teil einer Softwarearchitektur.

Die zentrale Frage lautet:

> Wie entwickelst du mit PostgreSQL, Spring Boot, Hibernate/JPA und Flyway eine robuste, wartbare und performante datenbankgestützte Anwendung?

Spring Boot ist in diesem Kurs die konkrete Lernumgebung {cite}`spring_boot_reference`. Für den Datenbankzugriff arbeiten wir mit Spring Data JPA und Hibernate/JPA {cite}`spring_data_jpa_reference` {cite}`hibernate_orm_user_guide`. Schemaänderungen werden mit Flyway als versionierte Migrationen gedacht {cite}`flyway_documentation`. PostgreSQL bleibt unser relationales Referenzsystem {cite}`postgresql_documentation`.

:::{important} Lernziele des Moduls
Nach Abschluss des Moduls kannst du:

- ein kleines Spring-Boot-Backend mit PostgreSQL fachlich sinnvoll strukturieren.
- Datenmodelle mit JPA Entities, Beziehungen, Constraints und DTO-Abgrenzung abbilden.
- Flyway-Migrationen planen, schreiben und Risiken von Schemaänderungen einschätzen.
- Transaktionsgrenzen im Anwendungscode mit `@Transactional` begründen.
- Repository Methods, JPQL und native SQL Queries situationsgerecht einsetzen.
- typische ORM-Probleme wie N+1, falsches Lazy Loading und ungeeignete Abfragen erkennen.
- Query-Performance mit `EXPLAIN`, einfachen Indexüberlegungen und API-Zugriffsmustern beurteilen.
- Integrationstests gegen echte PostgreSQL-Instanzen konzeptionell einordnen, etwa mit Testcontainers {cite}`testcontainers_documentation`.
:::

## Die Leitfallstudie

Wir arbeiten durchgehend mit einem **Ticket-System für internen Support**. Dieses System ist absichtlich nah an typischen Entwicklungsprojekten:

- Mitarbeitende erstellen Tickets.
- Support-Teams übernehmen Zuständigkeiten.
- Tickets haben Status, Priorität, Kommentare und Ereignisse.
- Labels erlauben flexible Kategorisierung.
- Reporting-Abfragen zeigen Trends und Engpässe.

Diese Fallstudie ist klein genug, damit du sie im Unterricht überblicken kannst. Gleichzeitig enthält sie genug Reibung für echte Datenbankentwicklungsfragen: Transaktionsgrenzen, n:m-Beziehungen, Migrationen, ORM-Ladestrategien, Reporting Queries und Performance.

## Aufbau des Moduls

Nach der Standortbestimmung folgt ein zusammenhängender zweiter Block. Er besteht aus drei Kapiteln, die bewusst aufeinander aufbauen: Zuerst klären wir, warum ein ORM in der Entwicklung eingesetzt wird und warum im Java-/Spring-Umfeld JPA mit Hibernate naheliegt. Danach stabilisieren wir das Datenbankschema mit Flyway-Migrationen. Zum Schluss lesen wir die High-Level-Architektur des Starterprojekts `db-2-app` und verfolgen, wie Spring Boot, JPA/Hibernate, Flyway und PostgreSQL im Request-Ablauf zusammenspielen.

Der rote Faden nach der Wiederholung lautet:

> Warum ORM? → Warum JPA/Hibernate im Java-Umfeld? → Wie entsteht das passende Schema kontrolliert mit Flyway? → Wie greifen die Spring-Boot-Schichten darauf zu?

Block 2 erfüllt damit diese Lernziele:

- Du kannst erklären, warum man ein ORM in der Anwendungsentwicklung einsetzt und wo seine Grenzen liegen.
- Du kannst begründen, warum JPA mit Hibernate im Java- und Spring-Boot-Umfeld verwendet wird.
- Du verstehst, wie JPA/Hibernate in Spring Boot über Dependencies, `application.yml`, Entity Mapping und Repository eingerichtet wird.
- Du kannst erklären, warum Flyway-Migrationen verwendet werden und warum gelaufene Migrationen nicht nachträglich geändert werden.
- Du verstehst die High-Level-Architektur von `db-2-app`: Controller, Service, Repository, Entity, Mapper, Flyway, Hibernate und PostgreSQL.

Das Modul umfasst acht Themenbereiche zu je drei Lektionen:

| Block | Thema | Schwerpunkt |
| --- | --- | --- |
| 1 | Wiederholung und Standortbestimmung | Relevantes Vorwissen aus **Relational Databases** aktivieren |
| 2.1 | Hibernate/JPA Grundlagen | ORM-Grundidee, JPA/Hibernate in Spring Boot einrichten, Entity Mapping, Repositories |
| 2.2 | Flyway und Schema Evolution | Migrationen, Datenmigrationen, sichere Änderungsschritte |
| 2.3 | Spring Boot, PostgreSQL und Datenbankzugriff | Projektstruktur, Request-Ablauf, Repository- und Service-Layer |
| 5 | Transaktionen und Datenkonsistenz | `@Transactional`, Rollback, Invarianten |
| 6 | Schema Design für Softwareprojekte | Constraints, IDs, Statusmodellierung, DTO-Abgrenzung |
| 7 | Query Design | Repository Methods, JPQL, native SQL und Reporting |
| 8 | Performance und ORM-Probleme | N+1, Lazy/Eager Loading, Pagination, `EXPLAIN`, Indexe |

## Arbeitsweise

Du wirst in diesem Modul viel lesen, vergleichen und begründen. Das ist Absicht. Datenbankentwicklung besteht nicht nur darin, Code zum Laufen zu bringen. Gute Entwicklerinnen und Entwickler können erklären, warum eine Beziehung so modelliert ist, warum eine Query so geschrieben wurde, wo eine Transaktion beginnt und weshalb eine Migration sicher oder riskant ist.

Die Blöcke folgen deshalb einem wiederkehrenden Muster:

1. Ein realistisches Problem aus der Softwareentwicklung.
2. Eine kompakte fachliche Einordnung.
3. Eine angeleitete Umsetzung oder Analyse.
4. Eine Transferfrage für ähnliche Situationen.

Im ersten Block beginnen wir mit einer Standortbestimmung. Sie zeigt, welche Grundlagen aus **Relational Databases** du bereits sicher einsetzen kannst und welche Themen in **Database Development** bewusst vertieft werden.
