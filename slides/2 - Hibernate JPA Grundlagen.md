---
theme: hftm
footer: 'Database Development | Hibernate/JPA Grundlagen'
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Hibernate/JPA Grundlagen</h1>
  <p class="date-author">Block 2, Teil 1 | Database Development | Autor: Simon Erhardt</p>
</div>

---
# Ziel dieses Teils

- erklären, warum man ein ORM in der Entwicklung einsetzt
- begründen, warum JPA/Hibernate im Java-Umfeld verwendet wird
- JPA/Hibernate in einem Spring-Boot-Projekt einrichten
- `pom.xml` und `application.yml` als Setup-Orte lesen
- Entity Mapping auf eine PostgreSQL-Tabelle verstehen
- Repository Interface und CRUD-Grundidee einordnen
- Flyway und Hibernate sauber trennen
- Entity, DTO, Mapper und Service unterscheiden

<!--
Hinweis für Dozenten: Den Block bewusst als Setup- und Orientierungsblock rahmen. Beziehungen und Performance kommen später.
-->

---
# Block-2-Faden

1. Warum ORM?
2. Warum JPA/Hibernate?
3. Warum Flyway-Migrationen?
4. Wie arbeitet `db-2-app`?

Heute bauen wir die Begriffe auf, damit Migration und Architektur danach Sinn ergeben.

---
# Anschluss an DB-1

Aus DB-1 brauchst du jetzt:

- Tabellen und Spalten
- Primärschlüssel
- Constraints
- Joins und einfache Abfragen
- Transaktionsgrundlagen
- Unterschied zwischen Datenmodell und Anwendungscode

Heute übersetzen wir das in Java.

---
# Warum ORM?

Java denkt in Objekten.  
PostgreSQL denkt in Tabellen.

Ein ORM hilft, diese beiden Modelle im Anwendungscode zu verbinden:

- Objekte laden und speichern
- Spalten und Felder zuordnen
- CRUD-Grundarbeit reduzieren
- Mapping zentral sichtbar machen

SQL bleibt trotzdem wichtig.

---
# Warum JPA/Hibernate?

| Baustein | Idee |
| --- | --- |
| JPA | Standardisierte ORM-Konzepte |
| Hibernate | Konkreter Provider |
| Spring Data JPA | Repository-Integration |

Im Java-/Spring-Umfeld ist diese Kombination verbreitet, weil Mapping, Repositories, Transaktionen und Tests gut zusammenarbeiten.

---
# Leitfrage

> Was muss in einem Spring-Boot-Projekt vorhanden sein, damit JPA/Hibernate sauber mit PostgreSQL arbeitet?

- Abhängigkeiten
- Datenbankverbindung
- Migration
- Entity Mapping
- Repository
- Service und Mapper

---
# Projekt

[`db-2-app`](https://github.com/erhardtconsulting/database-development-app)

```text
db-2-app
├── pom.xml
├── src/main/resources/application.yml
├── src/main/resources/db/migration/
└── src/main/java/.../ticket/
```

Wir lesen das Projekt wie ein Setup-Review.

---
# Wer macht was?

| Baustein | Verantwortung |
| --- | --- |
| JPA | Standard für ORM-Mapping |
| Hibernate | konkreter JPA-Provider |
| Spring Data JPA | Repository-Abstraktion |
| PostgreSQL-Treiber | technische Verbindung zur DB |
| Flyway | Schema versioniert erstellen |

---
# Dependency-Kette

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-data-jpa</artifactId>
</dependency>
```

- aktiviert Spring Data JPA
- bindet Hibernate ein
- scannt Repositories und Entities
- integriert JPA in den Spring Context

---
# PostgreSQL-Treiber

```xml
<dependency>
    <groupId>org.postgresql</groupId>
    <artifactId>postgresql</artifactId>
    <scope>runtime</scope>
</dependency>
```

Ohne Treiber:

```text
Java weiss nicht, wie es mit PostgreSQL sprechen soll.
```

---
# Flyway im Projekt

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-flyway</artifactId>
</dependency>
```

- Migrationen liegen in `db/migration`
- SQL erstellt das Schema
- Änderungen werden versioniert
- Hibernate prüft danach das Mapping

---
# `application.yml`

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5433/ticket_system
    username: ticket_user
    password: ticket_user
  jpa:
    hibernate:
      ddl-auto: validate
```

Das ist die Verbindung zwischen App und Datenbank.

---
# Welche Zeile bedeutet was?

| Einstellung | Bedeutung |
| --- | --- |
| `datasource.url` | PostgreSQL-Datenbank und Port |
| `datasource.username` | Datenbankbenutzer |
| `datasource.password` | Passwort |
| `ddl-auto: validate` | Hibernate prüft nur |
| `default_schema` | erwartetes PostgreSQL-Schema |
| `open-in-view: false` | Datenzugriff bleibt im Service sichtbar |

---
# Warum `validate`?

Nicht:

```yaml
ddl-auto: update
```

Sondern:

```yaml
ddl-auto: validate
```

- Flyway erstellt das Schema
- Hibernate verändert die DB nicht heimlich
- Mappingfehler werden beim Start sichtbar
- Migrationen bleiben nachvollziehbar

---
# Startreihenfolge

```text
Spring Boot startet
    |
DataSource verbindet PostgreSQL
    |
Flyway führt Migrationen aus
    |
Hibernate validiert Entities
    |
Repositorys sind nutzbar
```

---
# Entity Mapping

```java
@Entity
@Table(name = "tickets", schema = "app_starter")
class TicketEntity {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
}
```

- Klasse wird von JPA verwaltet
- Tabelle ist `app_starter.tickets`
- `id` ist der Primärschlüssel

---
# Spalten-Mapping

```java
@Column(name = "title")
private String title;

@Column(name = "status")
private String status;

@Column(name = "created_at", insertable = false, updatable = false)
private OffsetDateTime createdAt;
```

`created_at` kommt aus PostgreSQL, nicht aus dem Request.

---
# Verbindung zu DB-1

| DB-1 Begriff | JPA/Hibernate |
| --- | --- |
| Tabelle | `@Table` |
| Zeile | Entity-Objekt |
| Spalte | Feld mit `@Column` |
| Primärschlüssel | `@Id` |
| Identity-Spalte | `@GeneratedValue` |
| Constraint | bleibt in PostgreSQL |

---
# Repository

```java
interface TicketRepository extends JpaRepository<TicketEntity, Long> {

    List<TicketEntity> findByStatusOrderByCreatedAtDesc(String status);
}
```

- `TicketEntity`: verwaltete Entity
- `Long`: Typ des Primärschlüssels
- `findAll()` und `save()` kommen automatisch
- Query Method erzeugt eine Abfrage aus dem Namen

---
# Was macht die Query Method?

```java
findByStatusOrderByCreatedAtDesc("open")
```

Sinngemäss:

```sql
SELECT *
FROM app_starter.tickets
WHERE status = ?
ORDER BY created_at DESC;
```

Spring bindet den Parameter, du beurteilst die fachliche Lesbarkeit.

---
# Service als Nutzungsort

```java
@Transactional(readOnly = true)
List<TicketResponse> findTickets(String status) {
    List<TicketEntity> tickets = StringUtils.hasText(status)
            ? ticketRepository.findByStatusOrderByCreatedAtDesc(status)
            : ticketRepository.findAll();

    return tickets.stream()
            .map(ticketMapper::toResponse)
            .toList();
}
```

---
# Entity ist nicht API

```text
Request DTO
    |
Mapper
    |
Entity
    |
Repository
```

```text
Entity
    |
Mapper
    |
Response DTO
```

Entities gehören zur Datenbanknähe. DTOs gehören zur API.

---
# Mapper

```java
@Mapper(componentModel = "spring")
interface TicketMapper {
    TicketResponse toResponse(TicketEntity entity);

    @Mapping(target = "id", ignore = true)
    @Mapping(target = "createdAt", ignore = true)
    TicketEntity toEntity(CreateTicketRequest request);
}
```

Technische DB-Werte kommen nicht aus dem Request.

---
# Setup-Review

Prüfe im Projekt:

1. Sind JPA, PostgreSQL und Flyway in `pom.xml` vorhanden?
2. Zeigt `application.yml` auf die richtige Datenbank?
3. Sind Flyway- und Hibernate-Schema gleich?
4. Steht `ddl-auto` bewusst auf `validate`?
5. Passt `TicketEntity` zur Tabelle?
6. Nutzt der Service das Repository statt SQL im Controller?

---
# Typische Stolperstellen

- falscher Port in `datasource.url`
- falsches Schema bei Flyway oder Hibernate
- `ddl-auto: update` im Unterrichtsprojekt
- Entity-Feld ohne passende Spalte
- technische Felder aus dem Request übernehmen
- Entity direkt als API-Antwort verwenden

---
# Mini-Auftrag

Arbeite zu zweit:

1. Öffnet `pom.xml` und `application.yml`.
2. Markiert alle JPA/Hibernate-relevanten Stellen.
3. Verbindet jede Stelle mit einer Code-Datei.
4. Formuliert: Was würde beim Start fehlschlagen, wenn diese Stelle falsch wäre?

---
# Was du nach Block 2 können sollst

- erklären, warum ein ORM eingesetzt wird
- JPA als Standard und Hibernate als Provider unterscheiden
- JPA/Hibernate-Setup in Spring Boot erkennen
- `application.yml` für PostgreSQL und JPA erklären
- Flyway und Hibernate sauber trennen
- eine einfache Entity lesen
- ein `JpaRepository` einordnen
- Entity und DTO bewusst auseinanderhalten

---
# Nächster Teil in Block 2

## Flyway und Schema Evolution

- versionierte Migrationen
- `flyway_schema_history`
- sichere Schemaänderungen
- Flyway erstellt, Hibernate validiert
