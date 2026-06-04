---
theme: hftm
footer: 'Database Development | Transaktionen und Datenkonsistenz'
---
<!-- _class: lead -->

<div class="header-box">
  <p class="fachbereich">Informatik</p>
  <h1>Transaktionen und Datenkonsistenz</h1>
  <p class="date-author">Block 3 | Database Development | Autor: Simon Erhardt</p>
</div>

---
# Ziel dieses Blocks

- fachliche Transaktionsgrenzen begründen
- `@Transactional` im Service-Layer einordnen
- Commit und Rollback im Anwendungscode erklären
- Ticket, Kommentar und Event gemeinsam speichern
- externe Seiteneffekte abgrenzen
- Optimistic Locking als Grundidee verstehen
- Transaktionscode reviewen

---
# Ausgangspunkt

Ein Ticket wird nicht nur gespeichert.

Oft gehören dazu:

- Ticket-Zeile
- erster Kommentar
- Ereignis im Verlauf
- späterer Statuswechsel

Leitfrage:

> Was darf nie nur halb gespeichert werden?

---
# Normaler Lernpfad

Die Studierenden starten im Starterprojekt:

```text
db-2-app
```

Der Starter bleibt bewusst klein.

Checkpoints sind nur Hilfen für:

- Quereinstieg
- Nacharbeit
- Lösungseinsicht

---
# Checkpoint erzeugen

```bash
cd db-2-app
./course-state create block-3-start ../work/db-2-app-block-3
```

Lösung anschauen:

```bash
./course-state create block-3-complete ../work/db-2-app-block-3-loesung
```

---
# Fachlicher Vorgang

```text
POST /api/tickets
    |
Ticket speichern
    |
Kommentar speichern
    |
Event ticket_created schreiben
    |
COMMIT
```

Bei Fehler:

```text
ROLLBACK fuer alle Datenbankschritte
```

---
# Service als Grenze

| Schicht | Verantwortung |
| --- | --- |
| Controller | HTTP und DTO |
| Service | fachlicher Ablauf |
| Repository | Datenzugriff |
| PostgreSQL | Constraints und Speicherung |

Die Transaktionsgrenze gehört dorthin, wo der fachliche Ablauf bekannt ist.

---
# `@Transactional`

```java
@Transactional
TicketResponse createTicket(CreateTicketRequest request) {
    TicketEntity savedTicket = persistTicketWorkflow(request);
    return ticketMapper.toResponse(savedTicket);
}
```

Die Annotation ist nicht die Hauptidee.

Die Hauptidee ist die fachlich richtige Grenze.

---
# Commit

Eine Methode endet normal:

```text
Ticket gespeichert
Kommentar gespeichert
Event gespeichert
Methode endet ohne Fehler
COMMIT
```

Alle Änderungen werden dauerhaft.

---
# Rollback

Eine Runtime Exception läuft aus der Methode heraus:

```text
Ticket gespeichert
Kommentar gespeichert
Event scheitert
Exception verlaesst Methode
ROLLBACK
```

Kein halber Workflow bleibt übrig.

---
# Typischer Fehler

```java
@Transactional
void falsch() {
    ticketRepository.save(ticket);
    try {
        eventRepository.save(event);
    } catch (RuntimeException ex) {
        // Fehler wird verschluckt
    }
}
```

Problem:

Spring sieht am Methodenende keinen Fehler.

---
# Invarianten

Nach einem erfolgreichen Vorgang muss gelten:

- Ticketstatus ist gültig
- Startkommentar zeigt auf ein Ticket
- Statuswechsel schreibt ein Event
- geschlossenes Ticket wird nicht wieder geöffnet

Invarianten sind Review-Fragen, nicht nur Tests.

---
# Datenbank oder Service?

| Regel | Ort |
| --- | --- |
| Statuswerte sind begrenzt | PostgreSQL `CHECK` |
| Ticket braucht Titel | PostgreSQL und Request-Validierung |
| geschlossene Tickets nicht öffnen | Service |
| Statuswechsel erzeugt Event | Service-Transaktion |

---
# Migration V3

```sql
ALTER TABLE app_starter.tickets
    ADD COLUMN version BIGINT NOT NULL DEFAULT 0;
```

Zusätzlich:

- `ticket_comments`
- `ticket_events`
- Fremdschlüssel auf `tickets`

---
# Ereignisverlauf

Warum ein Event?

- Statuswechsel nachvollziehbar machen
- fachlichen Ablauf auditierbar machen
- spätere Reporting-Fragen vorbereiten
- Transaktion sichtbar machen

---
# Externe Seiteneffekte

Nicht alles gehört in dieselbe Transaktion.

Beispiele:

- E-Mail senden
- HTTP Call an Fremdsystem
- Message Queue

Eine Datenbanktransaktion kann diese Effekte nicht zurückrollen.

---
# Riskanter Ablauf

```text
Transaktion beginnt
Ticket speichern
E-Mail senden
Event speichern scheitert
ROLLBACK
```

Ergebnis:

- Ticket existiert nicht
- E-Mail ist trotzdem verschickt

Das ist ein falscher Systemprozess.

---
# Nebenläufigkeit

Zwei Personen lesen dasselbe Ticket:

```text
Supporter A liest version 0
Supporter B liest version 0
A speichert waiting -> version 1
B speichert closed mit version 0
```

Was soll passieren?

---
# Optimistic Locking

```java
@Version
@Column(name = "version")
private Long version;
```

Idee:

- gelesener Stand wird mitgespeichert
- Speichern prüft, ob der Stand noch aktuell ist
- bei Konflikt muss die Anwendung reagieren

---
# Code Reading

Im `block-3-complete`-Checkpoint prüfen:

- `TicketService`
- `V3__add_ticket_workflow_tables.sql`
- `TicketWorkflowTestcontainersIntegrationTest`
- `PATCH /api/tickets/{id}/status`

---
# Review-Fragen

- Was ist der fachliche Vorgang?
- Welche Tabellen werden geändert?
- Wo beginnt die Transaktion?
- Wo endet sie?
- Was löst Rollback aus?
- Gibt es externe Effekte?
- Braucht es Versionierung?

---
# Aufgabe

Analysiere den Ticket-Workflow:

1. Transaktionsgrenze markieren
2. Invariante formulieren
3. Rollback-Fall erklären
4. Statuswechsel reviewen
5. externen Seiteneffekt abgrenzen

---
# Merksatz

Eine Transaktion schützt keinen zufälligen Methodenblock.

Sie schützt einen fachlichen Zusammenhang.

---
# Ausblick

Block 4 fragt:

> Welche Regeln schützen wir dauerhaft im Schema?

Transaktionen schützen Abläufe.

Schema Design schützt gültige Zustände.
