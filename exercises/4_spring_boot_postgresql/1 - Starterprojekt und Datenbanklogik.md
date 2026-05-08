# Starterprojekt und Datenbanklogik

In diesem Teil von Block 2 arbeitest du mit dem kleinen Spring-Boot-Starterprojekt `db-2-app`. Das Projekt ist lauffähig, aber nicht fertig. Genau das ist Absicht: Du sollst die High-Level-Architektur verstehen und die Datenbanklogik als neuen Flyway-Schritt entwickeln und begründen.

Das Projekt verwendet Maven, Java 24 und Lombok. Schreibe für DTOs und einfache Datenklassen keine Java Records, sondern nutze die im Projekt gezeigten Lombok-Konventionen mit `@Value` oder `@Data`.

## Ziel

Du kannst den Datenfluss von einem HTTP Request bis zur PostgreSQL-Datenbank erklären und erkennst, welche Regeln in die Datenbank gehören.

## Aufgabe 1: Architektur lesen

Öffne das Starterprojekt und verfolge den Ablauf für:

```http
GET /api/tickets?status=open
```

Notiere:

- welche Klasse den Request entgegennimmt
- welche Klasse fachliche Abläufe koordiniert
- welche Methode den Datenbankzugriff kapselt
- welche Tabelle gelesen wird
- wo Flyway und Hibernate vor diesem Request bereits ihre Arbeit erledigt haben

## Aufgabe 2: Migration beurteilen

Lies die erste Flyway-Migration im Starterprojekt.

Beantworte:

- Welche fehlerhaften Daten könnte die Datenbank aktuell speichern?
- Welche Regeln prüft nur Java?
- Welche Regeln sollte PostgreSQL selbst absichern?
- Warum darf `V1__starter_ticket_schema.sql` nach der ersten Ausführung nicht einfach korrigiert werden?

## Aufgabe 3: Guided Gap mit neuer Migration schliessen

Fuehre den Guided-Gap-Test aus:

```bash
./mvnw -Pguided-gaps test
```

Der Test schlägt am Anfang erwartbar fehl. Erstelle eine neue Migration:

```text
src/main/resources/db/migration/V2__enforce_ticket_rules.sql
```

Ändere nicht `V1__starter_ticket_schema.sql`. Schreibe in `V2`, welche Regeln PostgreSQL ab jetzt selbst schützen soll:

- `title` darf nicht `NULL` sein.
- `status` darf nicht `NULL` sein.
- `status` darf nur fachlich erlaubte Werte enthalten, zum Beispiel `open`, `waiting`, `closed`.

Führe den Guided-Gap-Test danach erneut aus.

## Reflexion

Erkläre kurz: Warum reicht es in einer professionellen Anwendung nicht, nur im Controller oder im Service zu validieren?
