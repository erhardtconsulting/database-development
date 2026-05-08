---
theme: hftm
footer: 'Database Development | Spring Boot, PostgreSQL und Datenbankzugriff'
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Spring Boot, PostgreSQL und Datenbankzugriff</h1>
  <p class="date-author">Block 2, Teil 3 | Database Development | Autor: Simon Erhardt</p>
</div>

---
# Ziel dieses Teils

- vom SQL-Client zur Backend-Anwendung wechseln
- `db-2-app` als Spring-Boot-Starterprojekt verstehen
- JPA/Hibernate-Setup aus Teil 1 im Request-Ablauf wiederfinden
- Flyway-Migrationen aus Teil 2 als Schema-Basis einordnen
- PostgreSQL-Anbindung, Flyway und JPA einordnen
- Request-Ablauf durch Controller, Service und Repository verfolgen
- Datenbanklogik bewusst selbst entwickeln

<!--
Hinweis für Dozenten: Diesen Block nicht als "Spring Boot lernen" rahmen. Spring Boot ist das Werkzeug, Datenbankentwicklung bleibt das Thema.
-->

---
# Block-2-Faden

Wir setzen jetzt die Teile zusammen:

1. ORM und JPA/Hibernate erklären das Mapping.
2. Flyway erzeugt und entwickelt das Schema.
3. Spring Boot verbindet HTTP, Service, Repository und PostgreSQL.

Heute geht es um das Gesamtbild von `db-2-app`.

---
# Heute geht es um diese Leitfrage

> Was passiert zwischen einem HTTP Request und einer gespeicherten Tabellenzeile?

- Welche Schicht nimmt den Request entgegen?
- Wo liegt fachliche Koordination?
- Wer kapselt Datenbankzugriff?
- Welche Regeln muss PostgreSQL selbst schützen?

---
# Starterprojekt

```text
db-2-app
```

- Spring Boot 4.0.5
- Java 24
- Maven Wrapper
- Lombok statt Java Records
- Spring MVC, Spring Data JPA, Hibernate/JPA
- Flyway und PostgreSQL

<!--
Kurz zeigen: eigenes Repo/Submodule neben db-2. Nicht lange über Git sprechen, nur Orientierung geben.
-->

---
# Was ist absichtlich unfertig?

- minimale Ticket-Domäne
- bewusst schwache Flyway-Migration
- nur kleiner Ticket-Flow
- keine vollständige Ticket-System-Lösung
- Guided-Gap-Test schlägt am Anfang erwartbar fehl

Das ist kein Materialfehler.  
Das ist der Arbeitsauftrag.

---
# Projektstruktur

```text
db-2-app
├── pom.xml
├── src/main/resources/application.yml
├── src/main/resources/db/migration/
├── src/main/java/.../ticket/
└── src/test/java/...
```

- Build und Abhängigkeiten: `pom.xml`
- Konfiguration: `application.yml`
- Schemaänderungen: Flyway-Migrationen
- Anwendungscode: Controller, Service, Repository, Entity, DTO, Mapper

---
# Code-Konventionen

- keine Java Records in diesem Kursprojekt
- `@Value` für unveränderliche Antwort-DTOs und Value-Objekte
- `@Data` für JPA Entities, Request-DTOs und mutable Framework-Modelle
- Java 24 als Compile-Basis
- Streams dort nutzen, wo sie Lesbarkeit verbessern
- zentrale Datenbankregeln nicht nur in Java validieren

---
# Architekturüberblick

```text
Client / Test
    |
    v
TicketController
    |
    v
TicketService
    |
    v
TicketRepository
    |
    v
PostgreSQL
```

---
# Die Rollen der Schichten

| Schicht | Verantwortung |
| --- | --- |
| Controller | HTTP, Request-DTO, Response |
| Service | fachlicher Ablauf, Entscheidungen |
| Repository | Datenzugriff kapseln |
| Entity | JPA Mapping auf Tabelle |
| PostgreSQL | Daten dauerhaft speichern und schützen |

---
# Wo gehört welche Regel hin?

| Regel | Typischer Ort |
| --- | --- |
| Request ist syntaktisch lesbar | Controller |
| Ticket-Erstellung folgt fachlichem Ablauf | Service |
| Statusfilter wird als Parameter gebunden | Repository |
| `status` darf nur erlaubte Werte haben | PostgreSQL |
| `title` darf nicht leer oder `NULL` sein | PostgreSQL und Anwendung |

<!--
Diskussionsfrage: Welche Regeln gehören doppelt abgesichert, und warum?
-->

---
# Request-Ablauf

```http
GET /api/tickets?status=open
```

```text
Client
  -> TicketController
  -> TicketService
  -> TicketRepository
  -> PostgreSQL
  <- TicketResponse-Liste
```

---
# Guided Code Reading

Verfolge im Code:

1. Welche Controller-Methode nimmt den Request an?
2. Welche Service-Methode koordiniert den Ablauf?
3. Welche Repository-Methode kapselt den Filter?
4. Welche Tabelle wird gelesen?
5. Wo entsteht das Response-DTO?

---
# Repository Method

```java
List<TicketEntity> findByStatusOrderByCreatedAtDesc(String status);
```

- Spring Data leitet daraus eine Query ab
- Parameter werden sicher gebunden
- Methodennamen können lesbar sein
- Methodennamen können auch zu lang werden
- fachliche Entscheidung bleibt bei uns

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
  jpa:
    hibernate:
      ddl-auto: validate
```

---
# Warum ein eigenes Schema?

```text
ticket_system
├── public          vollständige Kurs-Fallstudie
└── app_starter    kleines Spring-Boot-Starterprojekt
```

- Referenzschema bleibt erhalten
- Starterprojekt kann unabhängig migrieren
- Flyway-Historie bleibt übersichtlich
- Studierende können Datenbanklogik gezielt ergänzen

---
# Startreihenfolge

```text
application.yml
    |
Spring Boot startet
    |
DataSource verbindet PostgreSQL
    |
Flyway führt Migrationen aus
    |
Hibernate validiert Mapping
    |
API ist bereit
```

---
# Setup-Check

```bash
cd db-2/postgres
podman compose up -d
```

```bash
cd ../../db-2-app
./mvnw test
```

- Java 24 verfügbar?
- Maven Wrapper ausführbar?
- PostgreSQL auf Port `5433` erreichbar?

---
# Anwendung starten

```bash
./mvnw spring-boot:run
```

API:

```http
GET  /api/tickets
GET  /api/tickets?status=open
POST /api/tickets
```

---
# Testprofile

| Befehl | Zweck |
| --- | --- |
| `./mvnw test` | schnelle Tests ohne Docker |
| `./mvnw -Ptestcontainers test` | isolierte echte PostgreSQL-DB |
| `./mvnw -Pdocker-compose test` | Kursdatenbank aus `db-2/postgres` |
| `./mvnw -Pguided-gaps test` | bewusst roter Engineering-Test |

---
# Warum Testcontainers?

- Integrationstest gegen echte PostgreSQL-Instanz
- keine Abhängigkeit von lokaler Kursdatenbank
- reproduzierbare Testumgebung
- Flyway und JPA werden real geprüft
- gut für CI und spätere Vertiefung

---
# Die schwache Migration

Die Startmigration ist absichtlich minimal.

Fragen:

- Welche fehlerhaften Daten könnte PostgreSQL aktuell speichern?
- Welche Spalten sollten verpflichtend sein?
- Welche Werte darf `status` annehmen?
- Welche Regel gehört nicht nur in Java?

---
# Guided Gap

```bash
./mvnw -Pguided-gaps test
```

Erwartung:

- Test ist am Anfang rot
- Fehlermeldung lesen
- Regel in Worten formulieren
- neue `V2`-Migration schreiben
- Test erneut ausführen

<!--
Betonen: Nicht "den Test austricksen", sondern die fachliche Regel in der Datenbank ausdrücken.
-->

---
# Beispiel einer Datenbankregel

Schwach:

```sql
status TEXT
```

Stärker:

```sql
ALTER TABLE app_starter.tickets
ALTER COLUMN status SET NOT NULL;

ALTER TABLE app_starter.tickets
ADD CONSTRAINT tickets_status_check
CHECK (status IN ('open', 'waiting', 'closed'));
```

---
# Mini-Auftrag

Arbeite zu zweit:

1. Lies `V1__starter_ticket_schema.sql`.
2. Notiere zwei fehlende Datenbankregeln.
3. Begründe, warum PostgreSQL diese Regeln kennen sollte.
4. Skizziere `V2__enforce_ticket_rules.sql`.

---
# Typische Fehlannahme

> "Wir validieren doch im Service, dann reicht das."

Warum das riskant ist:

- Daten können über andere Pfade entstehen
- Bugs umgehen Validierung
- spätere Migrationen verändern Annahmen
- Datenbank bleibt letzte Schutzlinie

---
# Was du nach Block 2 können sollst

- `db-2-app` lokal öffnen und testen
- Request-Ablauf durch die Layer erklären
- `application.yml`, Flyway und JPA einordnen
- Testprofile sinnvoll auswählen
- fehlende Datenbankregeln erkennen
- eine neue Migration begründet entwerfen

---
# Ausblick auf Block 5

## Transaktionen und Datenkonsistenz

- `@Transactional` gezielt einsetzen
- Commit und Rollback fachlich begründen
- Invarianten über mehrere Schreiboperationen schützen
- Fehlerfälle sichtbar testen
