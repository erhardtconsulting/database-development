# Transaktionsgrenzen im Ticket-Workflow

In dieser Aufgabe analysierst du, wie eine Spring-Boot-Anwendung fachliche Konsistenz schützt. Der Schwerpunkt liegt auf `@Transactional`, Rollback, Events und Optimistic Locking.

## Ziel

Du kannst eine Service-Transaktion begründen, einen Rollback-Fall erklären und unterscheiden, welche Regeln PostgreSQL schützt und welche Regeln im Service liegen.

## Vorbereitung

Arbeite im normalen Fall mit dem Starterprojekt `db-2-app` und entwickle die Schritte selbst weiter.

Falls du mitten in Block 3 einsteigst, erzeuge zuerst einen Arbeitsstand:

```bash
cd db-2-app
./course-state create block-3-start ../work/db-2-app-block-3
cd ../work/db-2-app-block-3
```

Falls du die Lösung lesen möchtest:

```bash
cd db-2-app
./course-state create block-3-complete ../work/db-2-app-block-3-loesung
cd ../work/db-2-app-block-3-loesung
```

## Aufgabe 1: Fachlichen Vorgang beschreiben

Beschreibe in eigenen Worten den Vorgang "Ticket erstellen".

Beantworte:

- Welche Tabellenänderungen gehören fachlich zusammen?
- Was wäre ein problematischer halber Zustand?
- Welche Invariante muss nach erfolgreicher Erstellung gelten?

## Aufgabe 2: Transaktionsgrenze markieren

Lies im Block-3-Lösungsstand die Klasse:

```text
src/main/java/ch/hftm/db2/ticketsystem/ticket/TicketService.java
```

Markiere:

- Wo beginnt die Transaktion?
- Welche Repository-Aufrufe liegen innerhalb der Transaktion?
- Wo endet die Transaktion?
- Warum liegt die Grenze im Service und nicht im Controller?

## Aufgabe 3: Migration V3 analysieren

Lies:

```text
src/main/resources/db/migration/V3__add_ticket_workflow_tables.sql
```

Beantworte:

- Welche neuen Tabellen entstehen?
- Welche Fremdschlüssel schützen den Zusammenhang mit `tickets`?
- Warum braucht `tickets` eine `version`-Spalte?
- Welche Regeln schützt PostgreSQL, welche nicht?

## Aufgabe 4: Rollback erklären

Lies im Test:

```text
src/test/java/ch/hftm/db2/ticketsystem/ticket/TicketWorkflowTestcontainersIntegrationTest.java
```

Suche den Test zum Rollback.

Erkläre:

- Welche Daten werden vor dem Fehler geschrieben?
- Welche Exception verlässt die Transaktion?
- Warum bleiben danach keine neuen Ticket-, Kommentar- oder Event-Zeilen übrig?
- Was würde passieren, wenn die Exception abgefangen und nicht weitergegeben würde?

## Aufgabe 5: Statuswechsel reviewen

Teste oder lies den Endpunkt:

```http
PATCH /api/tickets/{id}/status
```

Beispiel:

```json
{
  "status": "waiting",
  "reason": "Rueckfrage an Benutzer gesendet"
}
```

Beantworte:

- Welche Tabellen werden geändert?
- Welcher Event-Typ wird geschrieben?
- Welche Statuswechsel werden abgelehnt?
- Warum ist der Event-Eintrag Teil derselben Transaktion?

## Aufgabe 6: Externen Seiteneffekt abgrenzen

Stell dir vor, beim Statuswechsel soll zusätzlich eine E-Mail gesendet werden.

Diskutiere:

- Warum ist eine E-Mail mitten in der Datenbanktransaktion riskant?
- Was kann PostgreSQL bei einem Rollback zurückrollen?
- Was kann PostgreSQL nicht zurückrollen?
- Welche Alternative wäre in einem professionellen System sinnvoller?

## Aufgabe 7: Optimistic Locking einordnen

Lies in `TicketEntity` das Feld mit `@Version`.

Beantworte:

- Welches Problem entsteht, wenn zwei Personen dasselbe Ticket gleichzeitig bearbeiten?
- Welche Rolle spielt die `version`-Spalte?
- Was sollte die Anwendung bei einem Versionskonflikt tun?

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
