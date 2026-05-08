# Spring Boot, PostgreSQL und Datenbankzugriff

In diesem dritten Teil von Block 2 wechselst du von SQL im Datenbankclient zu SQL als Teil einer Backend-Anwendung. Das Ziel ist nicht, Spring Boot als Framework auswendig zu lernen. Du sollst verstehen, wie eine Anwendung mit PostgreSQL verbunden ist und welche Verantwortung die einzelnen Schichten übernehmen.

Aus dem ersten Teil von Block 2 kennst du die ORM-Grundidee und die JPA/Hibernate-Einrichtung des Projekts. Aus dem zweiten Teil kennst du Flyway als Werkzeug für kontrollierte Schema Evolution. Jetzt zoomen wir heraus und verfolgen, wie `pom.xml`, `application.yml`, Migration, `TicketEntity` und `TicketRepository` im Request-Ablauf mit Controller, Service, Mapper und PostgreSQL zusammenspielen.

Wir arbeiten weiter mit dem Starterprojekt `db-2-app`. Es basiert didaktisch auf der Layer-Struktur aus dem bestehenden ORM-Lernprojekt, wurde aber als eigene Ticket-System-Fallstudie für DB-2 angelegt. Technisch nutzt es Spring Boot 4.0.x, Maven und Java 24; Spring Boot 4.0 wurde am 20. November 2025 veröffentlicht und baut auf Spring Framework 7 auf {cite}`spring_boot_4_release`. Die aktuelle Spring-Boot-Dokumentation führt die 4.0.x-Linie als stabile Version {cite}`spring_boot_documentation_overview`.

Das Projekt ist bewusst klein und nicht fertig. Es startet, zeigt Controller, Service, Repository, Entity, DTO und Flyway-Migration, enthält aber gezielte Lücken in der Datenbanklogik. Diese Lücken sind kein Fehler im Material. Sie sind der Arbeitsauftrag.

:::{note} Code-Konvention
Im DB-2-Starterprojekt verwenden wir keine Java Records. Datenklassen werden mit Lombok modelliert: `@Value` für unveränderliche Antwortmodelle und `@Data` für JPA Entities, Request-DTOs und Framework-nahe mutable Klassen. Java 24 wird als Sprach- und Compile-Basis verwendet; Streams sollen dort eingesetzt werden, wo sie den Datenfluss klarer machen.
:::

:::{important} Lernziele
Nach diesem Block kannst du:

- den Datenfluss von einem HTTP Request bis zur PostgreSQL-Tabelle nachvollziehen.
- erklären, welche Rolle Controller, Service, Repository und Datenbank übernehmen.
- die PostgreSQL-Konfiguration einer Spring-Boot-Anwendung einordnen.
- einfache Repository Methods als sichere, parametrisierte Datenzugriffe lesen.
- die High-Level-Architektur von `db-2-app` mit Flyway, Hibernate/JPA und PostgreSQL erklären.
- begründen, welche Regeln in die Datenbank gehören und welche im Anwendungscode bleiben.
:::

## Architekturüberblick

Das Starterprojekt trennt HTTP, Fachlogik und Datenzugriff bewusst in eigene Schichten. Diese Trennung ist kein Selbstzweck: Sie macht sichtbar, wo eine Entscheidung getroffen wird und wo sie nur technisch ausgeführt wird.

```{mermaid}
flowchart TB
    Browser["Client oder Test<br/>HTTP Request"]

    subgraph App["Spring-Boot-Anwendung db-2-app"]
        Controller["TicketController<br/>HTTP und DTOs"]
        Service["TicketService<br/>fachlicher Ablauf"]
        Repository["TicketRepository<br/>Datenzugriff"]
        Mapper["TicketMapper<br/>Entity zu Response"]
        Entity["TicketEntity<br/>JPA Mapping"]
    end

    Database["PostgreSQL<br/>Schema app_starter"]

    Browser --> Controller
    Controller --> Service
    Service --> Repository
    Service --> Mapper
    Repository --> Entity
    Repository --> Database
```

Der Controller nimmt HTTP-Daten entgegen und gibt HTTP-Antworten zurück. Der Service koordiniert fachliche Abläufe. Das Repository kapselt den Datenzugriff. Die Entity beschreibt, wie Java-Objekte auf Tabellen abgebildet werden. PostgreSQL speichert nicht nur Daten, sondern schützt fachliche Regeln durch Constraints.

Die wichtigste Frage für DB-2 lautet deshalb nicht nur: "Wo steht welcher Code?" Sondern: "Welche Regel gehört in welche Schicht?"

```{mermaid}
flowchart LR
    Controller["Controller<br/>Request lesen<br/>Response liefern"]
    Service["Service<br/>Ablauf koordinieren<br/>Fachregeln entscheiden"]
    Repository["Repository<br/>Query kapseln<br/>Parameter binden"]
    Database["PostgreSQL<br/>Constraints erzwingen<br/>Daten dauerhaft schützen"]

    Controller --> Service --> Repository --> Database
```

## Vom Request zur Datenbank

Eine typische Anfrage läuft in dieser Reihenfolge durch die Anwendung:

```{mermaid}
sequenceDiagram
    autonumber
    participant Client as Client oder Test
    participant Controller as TicketController
    participant Service as TicketService
    participant Repository as TicketRepository
    participant PostgreSQL as PostgreSQL

    Client->>Controller: GET /api/tickets?status=open
    Controller->>Service: listTickets("open")
    Service->>Repository: findByStatusOrderByCreatedAtDesc("open")
    Repository->>PostgreSQL: parametrisierte SELECT-Abfrage
    PostgreSQL-->>Repository: Ticket-Zeilen
    Repository-->>Service: TicketEntity-Liste
    Service-->>Controller: TicketResponse-Liste
    Controller-->>Client: HTTP 200 + JSON
```

Im Starterprojekt kannst du diesen Ablauf an `GET /api/tickets?status=open` nachvollziehen. Die Repository Method `findByStatusOrderByCreatedAtDesc` zeigt, wie Spring Data aus einer Methodensignatur eine parametrisierte Abfrage ableitet. Das Framework nimmt Schreibarbeit ab, aber die fachliche Entscheidung bleibt bei dir: Ist diese Abfrage noch verständlich? Welche Spalten und Constraints braucht die Tabelle? Welche Werte darf `status` annehmen?

## Start und Datenbankmigration

Beim Start verbindet Spring Boot mehrere Bausteine: `application.yml` liefert die Datenbankkonfiguration, Flyway führt Migrationen aus, Hibernate/JPA prüft das Mapping, und erst danach ist die Anwendung sinnvoll benutzbar.

```{mermaid}
flowchart TB
    Config["application.yml<br/>Datasource, Flyway, JPA"]
    Boot["Spring Boot<br/>Application Context"]
    DataSource["DataSource<br/>PostgreSQL-Verbindung"]
    Flyway["Flyway<br/>Migration V1"]
    Hibernate["Hibernate/JPA<br/>Mapping validieren"]
    Api["API bereit<br/>/api/tickets"]
    Schema["PostgreSQL<br/>app_starter.tickets"]

    Config --> Boot
    Boot --> DataSource
    DataSource --> Flyway
    Flyway --> Schema
    DataSource --> Hibernate
    Hibernate --> Schema
    Hibernate --> Api
```

Diese Startreihenfolge ist didaktisch wichtig: Wenn die Migration eine Regel nicht enthält, kann der Anwendungscode diese Lücke zwar teilweise kaschieren, aber PostgreSQL schützt die Daten dann nicht selbst.

## Guided Gaps

Die erste Flyway-Migration im Starterprojekt erstellt eine absichtlich schwache Tabelle. Sie enthält ein minimales `tickets`-Schema, aber noch keine ausreichenden Pflichtfelder und keine Status-Constraint. Damit wird sichtbar, warum Datenbankentwicklung mehr ist als API-Validierung:

- Eine API kann Eingaben prüfen.
- Ein Service kann fachliche Abläufe koordinieren.
- Die Datenbank muss zentrale Invarianten trotzdem selbst schützen.

Die aktivierbare Engineering-Aufgabe liegt im Starterprojekt:

```bash
./mvnw -Pguided-gaps test
```

Dieser Test schlägt am Anfang erwartbar fehl. Er wird erst grün, wenn du eine neue Flyway-Migration schreibst, zum Beispiel:

```text
src/main/resources/db/migration/V2__enforce_ticket_rules.sql
```

Du änderst dafür nicht `V1__starter_ticket_schema.sql`. `V1` steht für den bereits gelaufenen Startzustand. `V2` beschreibt den nächsten Entwicklungsschritt und sorgt dafür, dass PostgreSQL grundlegende Ticket-Regeln erzwingt.

## Unterrichtsstruktur

1. Architekturüberblick: Spring Boot, PostgreSQL und Layered Architecture als Abschluss des Block-2-Fadens.
2. Datenbankkonfiguration, Repository-/Service-Zusammenspiel und sichere Parameter.
3. Guided Code Reading am Starterprojekt mit anschliessender Aufgabe zu einer neuen Flyway-Migration.
