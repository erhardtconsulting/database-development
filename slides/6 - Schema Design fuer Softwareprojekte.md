---
theme: hftm
footer: 'Database Development | Schema Design für Softwareprojekte'
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Schema Design für Softwareprojekte</h1>
  <p class="date-author">Block 4 | Database Development | Autor: Simon Erhardt</p>
</div>

---
# Ziel dieses Blocks

- technische IDs und fachliche Schlüssel unterscheiden
- Constraints als Schutzmechanismen begründen
- Status- und Wertemodellierung vergleichen
- Audit-Felder und Soft Deletes einordnen
- Schema, Entity, DTO und API-Modell trennen
- Schemaentscheidungen im Code Review begründen

---
# Anschluss an Block 3

Block 3:

> Transaktionen schützen fachliche Abläufe.

Block 4:

> Schema Design schützt gültige Datenzustände.

---
# Ausgangsfrage

Ein Ticket wird gespeichert mit:

- leerem Titel
- unbekanntem Status
- doppelter externer Referenz
- fehlender Priorität

Leitfrage:

> Welche Fehler darf die Datenbank nie dauerhaft akzeptieren?

---
# Wo Regeln wirken

| Ort | Schützt vor allem |
| --- | --- |
| Controller | syntaktisch ungültige Requests |
| Service | fachliche Abläufe |
| Entity | Mapping zwischen Java und Tabelle |
| PostgreSQL | dauerhaft ungültige Datenzustände |

<!--
Diskussion: Welche dieser Schutzschichten können durch einen anderen Schreibpfad umgangen werden?
-->

---
# Technische ID

```sql
id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY
```

- stabil
- kurz
- gut für Foreign Keys
- gut für ORM
- nicht zwingend sprechend für Menschen

---
# Fachliche Referenz

```sql
ALTER TABLE app_starter.tickets
    ADD COLUMN external_reference TEXT;
```

Beispiele:

- Monitoring-ID
- Supportnummer
- Referenz aus Umsystem

Nicht jede fachliche Referenz ist ein Primärschlüssel.

---
# Eindeutigkeit begründen

```sql
ALTER TABLE app_starter.tickets
    ADD CONSTRAINT tickets_external_reference_unique
    UNIQUE (external_reference);
```

Review-Fragen:

- Muss jeder Wert vorhanden sein?
- Muss jeder vorhandene Wert eindeutig sein?
- Darf sich der Wert später ändern?
- Was passiert nach einem Soft Delete?

---
# Constraints sind Design

| Constraint | Frage |
| --- | --- |
| `NOT NULL` | Ist der Wert fachlich zwingend? |
| `UNIQUE` | Darf der Wert mehrfach vorkommen? |
| `CHECK` | Gibt es einfache erlaubte Werte? |
| Foreign Key | Muss die Beziehung gültig bleiben? |

Constraints ersetzen keinen Service.

Sie machen Grundregeln dauerhaft sichtbar.

---
# Datenbank oder Service?

| Regel | Passender Ort |
| --- | --- |
| Statuswerte sind begrenzt | PostgreSQL |
| Ticket braucht Titel | PostgreSQL und Request-Validierung |
| Statuswechsel schreibt Event | Service-Transaktion |
| geschlossenes Ticket nicht öffnen | Service |
| Kommentar zeigt auf Ticket | Foreign Key |

---
# Priorität ergänzen

```sql
ALTER TABLE app_starter.tickets
    ADD COLUMN priority TEXT;

UPDATE app_starter.tickets
SET priority = 'normal'
WHERE priority IS NULL;

ALTER TABLE app_starter.tickets
    ALTER COLUMN priority SET NOT NULL;
```

Bestehende Daten werden mitgedacht.

---
# Wertebereich schützen

```sql
ALTER TABLE app_starter.tickets
    ADD CONSTRAINT tickets_priority_check
    CHECK (priority IN ('low', 'normal', 'high', 'urgent'));
```

Geeignet, wenn:

- Werteliste klein ist
- Werte selten ändern
- keine zusätzlichen Metadaten nötig sind

---
# Varianten für Status und Werte

| Variante | Stärke | Grenze |
| --- | --- | --- |
| `CHECK` | einfach und sichtbar | neue Werte brauchen Migration |
| PostgreSQL-Enum | stark typisiert | Änderung weniger flexibel |
| Referenztabelle | Metadaten möglich | mehr Modellaufwand |
| Java-Enum | bequem im Code | andere Schreibpfade ungeschützt |

<!--
Starke Studierende: Wann wäre eine Referenztabelle für Status besser als ein CHECK Constraint?
-->

---
# Audit-Felder

```text
created_at
updated_at
deleted_at
```

Fragen:

- Wann entstand die Zeile?
- Wann wurde sie zuletzt verändert?
- Warum ist sie nicht mehr in normalen Listen sichtbar?

---
# `updated_at`

```java
@PreUpdate
void markUpdated() {
    updatedAt = OffsetDateTime.now();
}
```

Das ist eine einfache Kurslösung.

Alternativen:

- Datenbank-Trigger
- JPA Auditing
- Event-Tabelle
- zentrale Audit-Komponente

---
# Soft Delete

```sql
ALTER TABLE app_starter.tickets
    ADD COLUMN deleted_at TIMESTAMPTZ;
```

Die Zeile bleibt erhalten.

Die Anwendung blendet sie aus.

---
# Soft Delete ist nicht gratis

| Nutzen | Risiko |
| --- | --- |
| Nachvollziehbarkeit | Queries vergessen Filter |
| Wiederherstellung möglich | `UNIQUE` Regeln werden schwieriger |
| Audit-Anforderungen | Tabellen wachsen |

Merksatz:

> Soft Delete ist eine Designentscheidung, kein Reflex.

---
# API-Endpunkt

```http
DELETE /api/tickets/{id}
```

Im Block-4-Lösungsstand:

```java
void deleteTicket(Long id) {
    TicketEntity ticket = findActiveTicket(id);
    ticket.markDeleted();
    ticketRepository.saveAndFlush(ticket);
}
```

---
# Listenabfrage

```java
List<TicketEntity> findByDeletedAtIsNullOrderByCreatedAtDesc();
```

Review-Frage:

> Welche späteren Queries müssen dieselbe Entscheidung beachten?

Ausblick auf Block 5:

Query Design beginnt bei solchen Annahmen.

---
# Vier Modelle

| Sicht | Aufgabe |
| --- | --- |
| Schema | dauerhafte Struktur und Regeln |
| Entity | ORM-Mapping |
| Request-DTO | Eingabe der API |
| Response-DTO | Vertrag nach aussen |

Nicht jede Spalte gehört in jede Antwort.

---
# Beispiel `deleted_at`

| Sicht | Enthalten? |
| --- | --- |
| Schema | ja |
| Entity | ja |
| Request | nein |
| Response | nein |

Warum?

`deleted_at` ist interne Speicher- und Filterlogik.

---
# Beispiel `initialComment`

| Sicht | Enthalten? |
| --- | --- |
| Schema `tickets` | nein |
| Entity `TicketEntity` | nein |
| Request | ja |
| Response | nein |

Warum?

Der Kommentar wird in `ticket_comments` gespeichert.

---
# Block-4-Checkpoint

```bash
cd db-2-app
./course-state create block-4-start ../work/db-2-app-block-4
```

Lösung:

```bash
./course-state create block-4-complete ../work/db-2-app-block-4-loesung
```

---
# Wichtige Dateien

```text
V4__improve_ticket_schema_design.sql
TicketEntity.java
CreateTicketRequest.java
TicketResponse.java
TicketService.java
TicketSchemaDesignTestcontainersIntegrationTest.java
```

Auftrag:

Reviewe nicht nur Code.  
Reviewe die Designentscheidung.

---
# Schema Review

Beantworte pro Regel:

- Welchen Fehler verhindert sie?
- Gilt sie für alle Schreibpfade?
- Ist sie im Schema sichtbar?
- Braucht sie zusätzlich Service-Logik?
- Erschwert sie spätere Änderungen?

---
# Mini-Review

Formuliere drei Sätze:

```text
Ich würde diese Regel in PostgreSQL schützen, weil ...
Ich würde diese Regel im Service schützen, weil ...
Ich würde diese Spalte nicht in die API geben, weil ...
```

---
# Übergang zu Block 5

Ein gutes Schema macht Queries nicht automatisch gut.

Aber es macht Annahmen sichtbar:

- Status
- Priorität
- fachliche Referenz
- aktive vs. gelöschte Tickets

Block 5 fragt:

> Wie lesen wir diese Daten gezielt und wartbar?
